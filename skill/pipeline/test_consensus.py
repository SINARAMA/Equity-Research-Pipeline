"""Fixtures for pipeline/consensus.py — every one encodes a defect found in live data.
No API calls: the defects are pinned so they cannot silently return."""
import sys, os, glob as _glob, datetime as _dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import consensus as C
from primitives import SourcingRaise

# The analysis date for the whole file. It was defined mid-file, beside V7; it is defined
# here because as_of is now a REQUIRED argument to bias_and_resolution(), year1_anchor()
# and current_fiscal_year() (P4.3/P5.6) and the V4 block above V7 needs it too.
AS_OF = _dt.date(2026, 8, 30)


def _rd(period, days=25):
    """A plausible reportedDate for a fixture quarter: the vendor's own rows always carry
    one, and bias_and_resolution() now REFUSES a row it cannot place against an as-of date
    (P5.6). Nothing about any expectation below moves — every date produced here is well
    inside AS_OF, so the same rows are selected as before."""
    return (_dt.date.fromisoformat(period) + _dt.timedelta(days=days)).isoformat()


ok = fail = 0
def check(name, cond, detail=""):
    global ok, fail
    print(f"  {'PASS' if cond else 'FAIL'}  {name}" + (f"   {detail}" if detail else ""))
    ok, fail = ok + bool(cond), fail + (not cond)

# ---- V1: the annual field vs the sum of its own quarters -------------------
print("\nV1  annual field vs quarterly sum")
GOOGL = dict(quarterlyEstimates=[{"horizon": h, "epsEstimateAverage": v} for h, v in
             [("2026-03-31", 2.7180), ("2026-06-30", 2.9420),
              ("2026-09-30", 3.0180), ("2026-12-31", 3.2300)]],
             annualEstimates=[{"horizon": "2026-12-31", "epsEstimateAverage": 20.6043}])
try:
    C.anchor_from_quarters(GOOGL); check("GOOGL 42% gap must RAISE", False, "no raise")
except SourcingRaise as e:
    check("GOOGL 42% gap must RAISE", e.code == "consensus.annual_vs_quarters", e.code)

ROL = dict(quarterlyEstimates=[{"horizon": h, "epsEstimateAverage": v} for h, v in
           [("2026-03-31", 0.2400), ("2026-06-30", 0.3300),
            ("2026-09-30", 0.3374), ("2026-12-31", 0.2900)]],
           annualEstimates=[{"horizon": "2026-12-31", "epsEstimateAverage": 1.1713}])
try:
    r = C.anchor_from_quarters(ROL)
    check("ROL 2.2% gap must PASS", r["gap"] < C.ANNUAL_TOL,
          f"anchor {r['anchor']:.4f} vs annual {r['annual_cross']:.4f} gap {r['gap']:.2%}")
except SourcingRaise as e:
    check("ROL 2.2% gap must PASS", False, e.code)

# ---- V2: split conventions in the estimate history -------------------------
print("\nV2  split-convention normalization (filed date, never a ratio)")
# v64 / P8.63: THIS FIXTURE WAS PART OF THE DEFECT. The second row took the vendor's real
# 1.3000 and relabelled it from its own 2022-06-30 onto 2022-09-30, which sits AFTER the
# 20:1 ex-date and so came through untouched for the wrong reason — the one row per split
# that the period-end cut got wrong is precisely the one that ends BEFORE the ex-date and
# is published after it, and moving it out of the fixture is what hid the 20x error for
# three releases. Both rows are the vendor's own now, verbatim from the shipped cache
# (GOOGL.EARNINGS_ESTIMATES.json 2022-06-30 = 1.3000; GOOGL.EARNINGS.json 2022-06-30
# reportedEPS 1.21, reportedDate 2022-07-26), and they carry the publication dates the
# lattice actually cuts on.
hist = [{"fiscalDateEnding": "2022-03-31", "estimatedEPS": "25.96", "reportedEPS": "24.62",
         "reportedDate": "2022-04-26"},
        {"fiscalDateEnding": "2022-06-30", "estimatedEPS": "1.30",  "reportedEPS": "1.21",
         "reportedDate": "2022-07-26"}]
norm, touched = C.normalize_estimate_history(hist, [("2022-07-18", 20.0)])
check("GOOGL pre-split row rescaled 20:1",
      abs(float(norm[0]["estimatedEPS"]) - 1.298) < 1e-6, f"{norm[0]['estimatedEPS']}")
check("GOOGL post-split row untouched", float(norm[1]["estimatedEPS"]) == 1.30)
check("no split -> nothing rescaled", C.normalize_estimate_history(hist, [])[1] == [])

# ---- V3: YTD stub in the annual array --------------------------------------
print("\nV3  YTD stub masquerading as a fiscal year")
rol_q = [{"fiscalDateEnding": "2026-03-31", "reportedEPS": "0.24"},
         {"fiscalDateEnding": "2026-06-30", "reportedEPS": "0.32"},
         {"fiscalDateEnding": "2025-03-31", "reportedEPS": "0.22"},
         {"fiscalDateEnding": "2025-06-30", "reportedEPS": "0.30"},
         {"fiscalDateEnding": "2025-09-30", "reportedEPS": "0.35"},
         {"fiscalDateEnding": "2025-12-31", "reportedEPS": "0.25"}]
rol_a = [{"fiscalDateEnding": "2026-06-30", "reportedEPS": "0.56"},
         {"fiscalDateEnding": "2025-12-31", "reportedEPS": "1.12"}]
kept, dropped = C.drop_ytd_stubs(rol_a, rol_q)
check("ROL H1 stub 0.56 dropped", len(dropped) == 1 and dropped[0]["period"] == "2026-06-30",
      str(dropped))
check("ROL real FY2025 1.12 kept", len(kept) == 1 and kept[0]["fiscalDateEnding"] == "2025-12-31")

# ---- V4: the bias term's resolution floor ----------------------------------
print("\nV4  bias vs the vendor's rounding resolution")
rol_surprise = [
    ("2026-06-30", "0.34", "0.32"), ("2026-03-31", "0.24", "0.24"),
    ("2025-12-31", "0.265", "0.25"), ("2025-09-30", "0.33", "0.35"),
    ("2025-06-30", "0.30", "0.30"),  ("2025-03-31", "0.22", "0.22"),
    ("2024-12-31", "0.2318", "0.23"), ("2024-09-30", "0.30", "0.29"),
    ("2024-06-30", "0.27", "0.27"),  ("2024-03-31", "0.20", "0.20"),
    ("2023-12-31", "0.21", "0.21"),  ("2023-09-30", "0.25", "0.28")]
rows = [{"fiscalDateEnding": d, "estimatedEPS": e, "reportedEPS": a, "reportedDate": _rd(d)}
        for d, e, a in rol_surprise]
b = C.bias_and_resolution(rows, AS_OF)
print(f"      ROL bias {b['bias']:+.2%}  resolution +/-{b['resolution']:.2%}  "
      f"n={b['n']}  zero-surprises {b['zero_share']:.0%}")
check("ROL bias is NOT assertable (rounding floor)", b["assertable"] is False, b["note"][:70])
# The claim is "the vendor's two-decimal print produces exact-zero surprises often
# enough that the bias cannot be resolved" — NOT the number 0.5, which was an artifact
# of the old 12-quarter window (50% there, 38% at the rulebook's cap of 8). Assert the
# claim, not the coincidence.
check("a large share of the window rounds to an exact-zero surprise",
      b["zero_share"] >= 0.33, f"{b['zero_share']:.0%} of {b['n']} quarters")

big = [{"fiscalDateEnding": f"202{i//4}-0{i%4+1}-30", "estimatedEPS": "10.00",
        "reportedEPS": "11.00", "reportedDate": "2021-06-15"} for i in range(8)]
bb = C.bias_and_resolution(big, AS_OF)
check("a real +10% bias on a high-EPS name IS assertable", bb["assertable"] is True,
      f"bias {bb['bias']:+.1%} vs resolution {bb['resolution']:.2%}")

try:
    C.bias_and_resolution(rows[:3], AS_OF); check("thin record must RAISE", False)
except SourcingRaise as e:
    check("thin record must RAISE", e.code == "consensus.surprise_record_thin")


# ---- V5: a payload must satisfy its own arithmetic before it is cached ------
print("\nV5  cache-write integrity (the payload's own redundancy)")
good = {"quarterlyEarnings": [
    {"fiscalDateEnding": "2024-12-31", "reportedEPS": "2.37", "estimatedEPS": "2.1895",
     "surprise": "0.1805", "surprisePercentage": "8.2439"},
    {"fiscalDateEnding": "2026-06-30", "reportedEPS": "4", "estimatedEPS": "4.38",
     "surprise": "-0.38", "surprisePercentage": "-8.6758"},
    {"fiscalDateEnding": "2022-05-31", "reportedEPS": "3.04", "estimatedEPS": "None",
     "surprise": "0", "surprisePercentage": "None"}]}
check("a self-consistent payload passes", C.check_earnings_integrity(good) == [])
check("a row the vendor left as the string 'None' is skipped, not failed",
      all(f["period"] != "2022-05-31" for f in C.check_earnings_integrity(good)))

import copy
bad = copy.deepcopy(good); bad["quarterlyEarnings"][0]["surprise"] = "0.1905"
f = C.check_earnings_integrity(bad)
check("a tampered surprise is caught", len(f) >= 1 and f[0]["field"] == "surprise", str(f[:1]))
bad2 = copy.deepcopy(good); bad2["quarterlyEarnings"][1]["surprisePercentage"] = "-9.9"
f2 = C.check_earnings_integrity(bad2)
check("a tampered surprise percentage is caught",
      any(x["field"] == "surprisePercentage" for x in f2), str(f2[:1]))
try:
    C.store("__ZZTEST", "EARNINGS", bad); check("store() REFUSES an inconsistent payload", False)
except SourcingRaise as e:
    check("store() REFUSES an inconsistent payload", e.code == "consensus.cache_integrity")
    os.remove(C.cache_path("__ZZTEST", "EARNINGS")) if os.path.exists(
        C.cache_path("__ZZTEST", "EARNINGS")) else None

# ---- V6: the fiscal calendar, not the calendar year ------------------------
print("\nV6  fiscal-year grouping (COST, 31 August)")
cost_a = [{"fiscalDateEnding": d, "reportedEPS": v} for d, v in
          [("2026-05-31", "14.36"), ("2025-08-31", "18.21"), ("2024-08-31", "16.36"),
           ("2023-08-31", "14.16"), ("2020-08-31", "6.92")]]
cost_q = [{"fiscalDateEnding": d, "reportedEPS": v} for d, v in
          [("2026-05-31", "4.93"), ("2026-02-28", "4.93"), ("2025-11-30", "4.5"),
           ("2025-08-31", "5.87"), ("2025-05-31", "4.28"), ("2025-02-28", "4.02"),
           ("2024-11-30", "4.04"), ("2020-08-31", "3.13"), ("2020-02-29", "1.89"),
           ("2019-11-30", "1.9")]]
check("fy_end_month ignores the stub and returns August", C.fy_end_month(cost_a) == 8,
      f"{C.fy_end_month(cost_a)}")
check("2025-11-30 belongs to FY ending 2026-08-31",
      str(C.fy_containing("2025-11-30", 8)) == "2026-08-31")
check("2026-09-30 belongs to the NEXT fiscal year",
      str(C.fy_containing("2026-09-30", 8)) == "2027-08-31")

cost_e = dict(quarterlyEstimates=[{"horizon": h, "epsEstimateAverage": v} for h, v in
              [("2026-11-30", 4.8656), ("2026-08-31", 6.5648), ("2026-05-31", 4.9230),
               ("2026-02-28", 4.5447), ("2025-11-30", 4.2779)]],
              annualEstimates=[{"horizon": "2026-08-31", "epsEstimateAverage": 20.5905}])
a = C.fiscal_year_anchor(cost_e, "2026-08-31")
check("FY2026 sums Nov-Aug, not the four 2026-dated rows",
      a["quarters"] == ["2025-11-30", "2026-02-28", "2026-05-31", "2026-08-31"], str(a["quarters"]))
check("and the anchor is 20.3104, not 20.8981", abs(a["anchor"] - 20.3104) < 1e-4,
      f"{a['anchor']:.4f}")
wrong = 4.8656 + 6.5648 + 4.9230 + 4.5447        # what calendar-year grouping used to sum
check("THE PIN: the calendar-year set passes the annual cross-check anyway",
      abs(20.5905 - wrong) / wrong < C.ANNUAL_TOL,
      f"wrong sum {wrong:.4f} vs annual 20.5905 = {abs(20.5905-wrong)/wrong:.2%} — V1 cannot catch this")

kept, dropped = C.drop_ytd_stubs(cost_a, cost_q)
byp = {d["period"]: d for d in dropped}
check("the May YTD stub is dropped as annual.ytd_stub",
      byp.get("2026-05-31", {}).get("reason") == "annual.ytd_stub", str(list(byp)))
check("a year the vendor is short a quarter is annual.quarter_missing, NOT a stub",
      byp.get("2020-08-31", {}).get("reason") == "annual.quarter_missing",
      str(byp.get("2020-08-31", {}).get("reason")))
check("a real complete fiscal year is kept",
      any(r["fiscalDateEnding"] == "2025-08-31" for r in kept))

many = dict(quarterlyEstimates=[{"horizon": f"{y}-{m}", "epsEstimateAverage": 1.0}
                                for y in (2017, 2026) for m in ("03-31", "06-30", "09-30", "12-31")],
            annualEstimates=[{"horizon": "2026-12-31", "epsEstimateAverage": 4.0}])
try:
    C.anchor_from_quarters(many); check("8 quarters with no selector must RAISE", False)
except SourcingRaise as e:
    check("8 quarters with no selector must RAISE",
          e.code == "consensus.quarter_selection_ambiguous", e.code)
r = C.anchor_from_quarters(many, fy_label="2026-12-31")
check("with a fiscal year named, it picks that year's four",
      r["quarters"] == ["2026-03-31", "2026-06-30", "2026-09-30", "2026-12-31"])

# ---- V7: the two admissible year-1 constructions must agree ----------------
print("\nV7  est-only vs actual+est (the GOOGL basis conflict)")
g_e = dict(quarterlyEstimates=[{"horizon": h, "epsEstimateAverage": v} for h, v in
           [("2026-03-31", 2.6706), ("2026-06-30", 2.8905),
            ("2026-09-30", 3.0078), ("2026-12-31", 3.3391)]],
           annualEstimates=[{"horizon": "2026-12-31", "epsEstimateAverage": 20.6043},
                            {"horizon": "2027-12-31", "epsEstimateAverage": 14.8373}])
g_s = {"quarterlyEarnings": [
    {"fiscalDateEnding": "2026-06-30", "reportedDate": "2026-07-22", "reportedEPS": "9.11",
     "estimatedEPS": "2.88", "surprise": "6.23", "surprisePercentage": "216.3194"},
    {"fiscalDateEnding": "2026-03-31", "reportedDate": "2026-04-29", "reportedEPS": "5.11",
     "estimatedEPS": "2.53", "surprise": "2.58", "surprisePercentage": "101.9763"}]}
try:
    C.year1_anchor(g_e, g_s, as_of=AS_OF); check("GOOGL 72.7% construction split must RAISE", False)
except SourcingRaise as e:
    check("GOOGL 72.7% construction split must RAISE",
          e.code == "consensus.anchor_construction_split", e.code)
    check("and V7 must beat V1 to the diagnosis", "annual field" not in str(e), str(e)[:60])

j_e = dict(quarterlyEstimates=[{"horizon": h, "epsEstimateAverage": v} for h, v in
           [("2026-03-31", 1.4463), ("2026-06-30", 1.7312),
            ("2026-09-30", 2.1402), ("2026-12-31", 2.2997)]],
           annualEstimates=[{"horizon": "2026-12-31", "epsEstimateAverage": 7.8250}])
j_s = {"quarterlyEarnings": [
    {"fiscalDateEnding": "2026-06-30", "reportedDate": "2026-07-15", "reportedEPS": "1.91",
     "estimatedEPS": "1.71", "surprise": "0.2", "surprisePercentage": "11.6959"},
    {"fiscalDateEnding": "2026-03-31", "reportedDate": "2026-04-15", "reportedEPS": "1.49",
     "estimatedEPS": "1.45", "surprise": "0.04", "surprisePercentage": "2.7586"}]}
a = C.year1_anchor(j_e, j_s, as_of=AS_OF)
check("JBHT's 2.9% split is inside tolerance and passes",
      abs(a["construction_gap"] - 0.0292) < 5e-4, f"{a['construction_gap']:.2%}")
check("a reported quarter is recorded as such", a["reported_quarters"] ==
      ["2026-03-31", "2026-06-30"], str(a["reported_quarters"]))

c_e = dict(quarterlyEstimates=[{"horizon": h, "epsEstimateAverage": v} for h, v in
           [("2025-11-30", 4.2779), ("2026-02-28", 4.5447),
            ("2026-05-31", 4.9230), ("2026-08-31", 6.5648)]],
           annualEstimates=[{"horizon": "2026-08-31", "epsEstimateAverage": 20.5905},
                            {"horizon": "2027-08-31", "epsEstimateAverage": 22.7055}])
try:
    C.year1_anchor(c_e, None, as_of=AS_OF); check("a fiscal year 1 day from closing must RAISE", False)
except SourcingRaise as e:
    check("a fiscal year 1 day from closing must RAISE", e.code == "consensus.fy_nearly_closed", e.code)
a = C.year1_anchor(c_e, None, as_of=_dt.date(2026, 3, 1))
check("and the same year 6 months earlier anchors normally",
      abs(a["anchor"] - 20.3104) < 1e-4, f"{a['anchor']:.4f}")


# ---- V8: the code's window must be the window the rulebook states ---------
print("\nV8  the bias window matches rule C3's cap (tabletop pair #3, 2026-08-30)")
check("BIAS_WINDOW is 8, not 12", C.BIAS_WINDOW == 8, f"{C.BIAS_WINDOW}")
check("MIN_SURPRISES is 6 of 8", C.MIN_SURPRISES == 6)
jbht = [{"fiscalDateEnding": d, "estimatedEPS": e, "reportedEPS": a, "reportedDate": _rd(d)}
        for d, e, a in [
    ("2026-06-30","1.71","1.91"), ("2026-03-31","1.45","1.49"), ("2025-12-31","1.81","1.9"),
    ("2025-09-30","1.46","1.76"), ("2025-06-30","1.3","1.31"),  ("2025-03-31","1.14","1.17"),
    ("2024-12-31","1.62","1.53"), ("2024-09-30","1.39","1.49"), ("2024-06-30","1.48","1.32"),
    ("2024-03-31","1.51","1.22"), ("2023-12-31","1.74","1.47"), ("2023-09-30","1.83","1.8")]]
b8, b12 = C.bias_and_resolution(jbht, AS_OF), C.bias_and_resolution(jbht, AS_OF, window=12)
check("THE PIN: 8 vs 12 is material, not cosmetic",
      b8["assertable"] and not b12["assertable"],
      f"w=8 {b8['bias']:+.2%} ASSERTED · w=12 {b12['bias']:+.2%} not asserted — a "
      f"{abs(b8['bias']-b12['bias']):.1%} swing in the year-1 anchor")
check("a longer window does NOT improve the resolution floor",
      abs(b8["resolution"] - b12["resolution"]) / b12["resolution"] < 0.10,
      f"{b8['resolution']:.2%} vs {b12['resolution']:.2%} — tick/scale, not a standard error")


# ---- P5.2: the annual cross-check takes its row BY KEY -----------------------
# `cross = ann.get(akey) or ann[sorted(ann)[0]]` substituted the OLDEST annual row in the
# payload whenever the right one was absent OR legitimately zero, so FY2026 reconciled
# against 2017 and V1 reported a PASS.
print("\nP5.2  the annual cross-check may not borrow another year's row")
_p52q = [{"horizon": h, "epsEstimateAverage": 1.20} for h in
         ("2026-03-31", "2026-06-30", "2026-09-30", "2026-12-31")]
p52_zero = dict(quarterlyEstimates=_p52q,
                annualEstimates=[{"horizon": "2017-12-31", "epsEstimateAverage": 4.90},
                                 {"horizon": "2026-12-31", "epsEstimateAverage": 0.0}])
try:
    r = C.anchor_from_quarters(p52_zero, fy_label="2026-12-31")
    got, detail = False, (f"no raise: annual_cross {r['annual_cross']} gap {r['gap']:.2%} — "
                          f"the FY2026 sum {r['anchor']:.2f} reconciled against 2017")
except SourcingRaise as e:
    got, detail = e.code == "consensus.annual_vs_quarters", e.code
check("P5.2 a FY2026 annual row of 0.0 must NOT fall through to the 2017 row", got, detail)

p52_gone = dict(quarterlyEstimates=_p52q,
                annualEstimates=[{"horizon": "2017-12-31", "epsEstimateAverage": 4.90}])
try:
    r = C.anchor_from_quarters(p52_gone, fy_label="2026-12-31")
    got, detail = False, f"no raise: annual_cross {r['annual_cross']} gap {r['gap']:.2%}"
except SourcingRaise as e:
    got, detail = e.code == "consensus.annual_row_missing", e.code
check("P5.2 an ABSENT FY2026 annual row raises rather than borrowing 2017", got, detail)

# ---- P5.6: as_of, and the floor counted on the pairs actually measured -------
print("\nP5.6  bias_and_resolution: reportedDate vs the as-of date, and MIN_SURPRISES")
# Six quarters the market knew by 2026-03-01, all zero-surprise; four it did not learn
# until 2026-04..2027-01, each a +39% beat. Unfiltered, the newest eight pool to +19.50%.
p56 = [{"fiscalDateEnding": d, "estimatedEPS": e, "reportedEPS": a, "reportedDate": rd}
       for d, e, a, rd in [
           ("2026-12-31", "1.00", "1.39", "2027-01-20"),
           ("2026-09-30", "1.00", "1.39", "2026-10-20"),
           ("2026-06-30", "1.00", "1.39", "2026-07-20"),
           ("2026-03-31", "1.00", "1.39", "2026-04-20"),
           ("2025-09-30", "1.00", "1.00", "2025-10-20"),
           ("2025-06-30", "1.00", "1.00", "2025-07-20"),
           ("2025-03-31", "1.00", "1.00", "2025-04-20"),
           ("2024-12-31", "1.00", "1.00", "2025-01-20"),
           ("2024-09-30", "1.00", "1.00", "2024-10-20"),
           ("2024-06-30", "1.00", "1.00", "2024-07-20")]]
try:
    b56 = C.bias_and_resolution(p56, _dt.date(2026, 3, 1))
    got = abs(b56["bias"]) < 1e-12 and b56["n"] == 6 and b56["assertable"] is False
    detail = f"bias {b56['bias']:+.2%} on n={b56['n']}"
except Exception as e:
    got, detail = False, f"{type(e).__name__}: {str(e)[:90]}"
check("P5.6a a backtest at 2026-03-01 must not pool quarters reported after it "
      "(+19.50% of pure hindsight)", got, detail)

# Six rows clear the "6 of 8" floor; five of them carry estimatedEPS 0 and are dropped
# INSIDE the loop, leaving a +30.0% bias and a 0.0 dispersion asserted from ONE quarter.
p56b = [{"fiscalDateEnding": d, "estimatedEPS": e, "reportedEPS": a, "reportedDate": _rd(d)}
        for d, e, a in [("2026-06-30", "1.00", "1.30"), ("2026-03-31", "0", "0.10"),
                        ("2025-12-31", "0", "0.11"), ("2025-09-30", "0", "0.12"),
                        ("2025-06-30", "0", "0.13"), ("2025-03-31", "0", "0.14")]]
try:
    b = C.bias_and_resolution(p56b, AS_OF)
    got, detail = False, (f"no raise: bias {b['bias']:+.1%} dispersion {b['dispersion']:.4f} "
                          f"assertable {b['assertable']} from n={b['n']}")
except SourcingRaise as e:
    got, detail = e.code == "consensus.surprise_record_thin", e.code
except Exception as e:                       # noqa: BLE001 — the defect itself
    got, detail = False, f"{type(e).__name__}: {str(e)[:70]}"
check("P5.6b MIN_SURPRISES is counted on the measured pairs, not the rows", got, detail)
# ...and the floor is not simply always firing: six rows carrying six real surprises pass.
p56c = [dict(r, estimatedEPS="1.00", reportedEPS="1.02") for r in p56b]
try:
    b = C.bias_and_resolution(p56c, AS_OF)
    got, detail = b["n"] == 6, f"n={b['n']} bias {b['bias']:+.2%}"
except Exception as e:                       # noqa: BLE001
    got, detail = False, f"{type(e).__name__}: {str(e)[:70]}"
check("P5.6b and six MEASURABLE pairs still clear the floor", got, detail)

# ---- P5.10: a 52/53-week fiscal year is selectable at all --------------------
print("\nP5.10  the 52/53-week filer (fy end 2026-12-26, quarters that drift with it)")
p510 = dict(quarterlyEstimates=[{"horizon": h, "epsEstimateAverage": v} for h, v in
            [("2026-03-28", 1.10), ("2026-06-27", 1.20),
             ("2026-09-26", 1.30), ("2026-12-26", 1.40)]],
            annualEstimates=[{"horizon": "2026-12-26", "epsEstimateAverage": 5.02}])
try:
    r = C.anchor_from_quarters(p510, fy_label="2026-12-26")
    got = (r["quarters"] == ["2026-03-28", "2026-06-27", "2026-09-26", "2026-12-26"]
           and abs(r["anchor"] - 5.00) < 1e-9)
    detail = f"anchor {r['anchor']:.4f} from {r['quarters']}"
except SourcingRaise as e:
    got, detail = False, f"{e.code}: {e.reason[:70]}"
check("P5.10 fy_label 2026-12-26 selects its own four quarters "
      "(it used to yield 0 and block the whole class)", got, detail)
sel510 = C.quarters_of_fy(["2025-12-27", "2026-03-28", "2026-06-27", "2026-09-26",
                           "2026-12-26", "2027-03-27"], "2026-12-26")
check("P5.10 and the adjacent fiscal years' quarters are still excluded",
      sel510 == ["2026-03-28", "2026-06-27", "2026-09-26", "2026-12-26"], str(sel510))

# ---- P5.13: the split argument is [(EX_DATE, factor)] ------------------------
print("\nP5.13  normalize_estimate_history refuses primitives.split_events' shape")
try:
    C.normalize_estimate_history(hist, [("2022-06-30", 20.0, "2022-07-20")])
    got, detail = False, "no raise — a (context_end, factor, first_filed) triple was accepted"
except SourcingRaise as e:
    got, detail = e.code == "consensus.split_effective_date_required", e.code
check("P5.13 a primitives.split_events 3-tuple is REFUSED, not silently rescaled on",
      got, detail)
check("P5.13 and a genuine (ex_date, factor) pair still normalizes",
      abs(float(C.normalize_estimate_history(hist, [("2022-07-18", 20.0)])[0][0]
                ["estimatedEPS"]) - 1.298) < 1e-6)

# ---- P4.3 (consensus half): as_of is required, never the wall clock ----------
print("\nP4.3  the consensus layer's as_of defaulted to today; it is required now")
try:
    C.current_fiscal_year(c_e, None)
    got, detail = False, "no raise — as_of fell back to the wall clock"
except SourcingRaise as e:
    got, detail = e.code == "asof.required", e.code
check("P4.3 current_fiscal_year(payload, None) raises asof.required", got, detail)
try:
    C.year1_anchor(c_e, None, None)
    got, detail = False, "no raise — as_of fell back to the wall clock"
except SourcingRaise as e:
    got, detail = e.code == "asof.required", e.code
check("P4.3 year1_anchor(payload, earnings, None) raises asof.required", got, detail)


# ---- P8.18: the vendor's tick is a property of the FIELD, not of one print ---
# `decimals = min(ticks)` and `_tick(row_value)` counted characters after the "." in a
# single JSON number, so a STRIPPED TRAILING ZERO read as coarse quotation. These are the
# eight WSO quarters the 2026-08-30 cache carries, verbatim, including the 2026-06-30 row
# that prints reportedEPS "4" where its own arithmetic (4.38 + -0.38) pins the value at
# 4.00 to the cent.
print("\nP8.18  the decimal tick is the field's finest print, not one row's formatting")
WSO_W8 = [
    ("2026-06-30", "2026-07-29", "4.38", "4",      "-0.38",  "-8.6758"),
    ("2026-03-31", "2026-04-28", "1.68", "1.87",   "0.19",   "11.3095"),
    ("2025-12-31", "2026-02-17", "1.96", "1.68",   "-0.28",  "-14.2857"),
    ("2025-09-30", "2025-10-29", "4.29", "3.98",   "-0.31",  "-7.2261"),
    ("2025-06-30", "2025-07-30", "4.83", "4.52",   "-0.31",  "-6.4182"),
    ("2025-03-31", "2025-04-23", "2.25", "1.93",   "-0.32",  "-14.2222"),
    ("2024-12-31", "2025-02-18", "2.1895", "2.37", "0.1805", "8.2439"),
    ("2024-09-30", "2024-10-23", "4.74", "4.22",   "-0.52",  "-10.9705")]
_wso = [{"fiscalDateEnding": d, "reportedDate": rd, "estimatedEPS": e, "reportedEPS": a,
         "surprise": s, "surprisePercentage": p} for d, rd, e, a, s, p in WSO_W8]


def _pad(rows):
    """The SAME payload with the encoder's stripped trailing zeros put back — "4" -> "4.00".
    Not one measured quantity changes; only the formatting does."""
    out = []
    for r in rows:
        r = dict(r)
        for k in ("estimatedEPS", "reportedEPS", "surprise", "surprisePercentage"):
            v = str(r.get(k))
            if v == "None" or r.get(k) is None:
                continue
            if (len(v.split(".")[1]) if "." in v else 0) < 2:
                r[k] = f"{float(v):.2f}"
        out.append(r)
    return out


for r_shipped, r_padded in [(_wso, _pad(_wso))]:
    b_ship = C.bias_and_resolution(r_shipped, AS_OF)
    b_pad = C.bias_and_resolution(r_padded, AS_OF)
    check("P8.18 THE INVARIANCE: restoring stripped trailing zeros must not move the "
          "resolution", abs(b_ship["resolution"] - b_pad["resolution"]) < 1e-12
          and b_ship["decimals"] == b_pad["decimals"]
          and b_ship["assertable"] == b_pad["assertable"],
          f'shipped +/-{b_ship["resolution"]:.4%} (dp {b_ship["decimals"]}, '
          f'assertable {b_ship["assertable"]}) vs padded +/-{b_pad["resolution"]:.4%} '
          f'(dp {b_pad["decimals"]}, assertable {b_pad["assertable"]})')
    check("P8.18 and the bias itself never moved — only the floor it is judged against",
          abs(b_ship["bias"] - b_pad["bias"]) < 1e-12 and abs(b_ship["bias"] + 0.0528064) < 1e-6,
          f'{b_ship["bias"]:+.6%}')
    check("P8.18 WSO reads to the CENT: decimals 2, +/-0.1520%, and the -5.2806% bias is "
          "ASSERTED", b_ship["decimals"] == 2
          and abs(b_ship["resolution"] - 0.00151979) < 1e-8 and b_ship["assertable"] is True,
          f'dp {b_ship["decimals"]} res +/-{b_ship["resolution"]:.4%} '
          f'assertable {b_ship["assertable"]} — was dp 0, +/-15.1979%, False')

# THE OTHER HALF OF THE ARGUMENT: a vendor that genuinely quotes to the dollar must still
# read as a $1 tick. It is distinguished by the rest of the FIELD — no fractional digit
# prints anywhere in the window — where a stripped zero sits beside finer prints.
_dollar = [{"fiscalDateEnding": d, "reportedDate": _rd(d), "estimatedEPS": e,
            "reportedEPS": a}
           for d, e, a in [("2026-06-30", "100", "103"), ("2026-03-31", "98", "101"),
                           ("2025-12-31", "104", "106"), ("2025-09-30", "96", "99"),
                           ("2025-06-30", "101", "103"), ("2025-03-31", "99", "102"),
                           ("2024-12-31", "97", "100"), ("2024-09-30", "102", "104")]]
bd = C.bias_and_resolution(_dollar, AS_OF)
check("P8.18 a vendor genuinely quoting to the DOLLAR still reads tick 1.0, not 0.01",
      bd["decimals"] == 0 and abs(bd["resolution"] - 0.5 / 99.625) < 1e-9,
      f'dp {bd["decimals"]} res +/-{bd["resolution"]:.4%}')

# V5, the same root cause at the cache boundary. The row-local tick gave the "4" row a
# tolerance of 0.51 on a $4 EPS, which is wide enough to swallow a surprise corrupted from
# -0.38 to -0.87; the identical corruption on a row printed "4.00" was caught.
_wso_pay = {"quarterlyEarnings": [dict(r) for r in _wso]}
check("P8.18 the real WSO window is internally consistent and still passes V5",
      C.check_earnings_integrity(_wso_pay) == [], str(C.check_earnings_integrity(_wso_pay)))
_corrupt = {"quarterlyEarnings": [dict(r) for r in _wso]}
_corrupt["quarterlyEarnings"][0].update(surprise="-0.87", surprisePercentage="-19.8630")
f818 = C.check_earnings_integrity(_corrupt)
check("P8.18 a surprise corrupted -0.38 -> -0.87 on the coarse-printed row is CAUGHT",
      any(x["period"] == "2026-06-30" and x["field"] == "surprise" for x in f818),
      str(f818[:1]) or "no failure reported — tol 0.51 swallowed a 0.49 error")
_corrupt_pad = {"quarterlyEarnings": _pad(_corrupt["quarterlyEarnings"])}
check("P8.18 and V5's verdict is invariant to the trailing zero too",
      [dict(x, tol=None) for x in f818]
      == [dict(x, tol=None) for x in C.check_earnings_integrity(_corrupt_pad)],
      str(C.check_earnings_integrity(_corrupt_pad)[:1]))
try:
    C.bias_and_resolution([dict(r, estimatedEPS="4.38e0") for r in _wso], AS_OF)
    got, detail = False, "no raise — an exponent print was counted as 0 decimals"
except SourcingRaise as e:
    got, detail = e.code == "consensus.tick_unreadable", e.code
check("P8.18 an exponent-notation print RAISES rather than reading as a $1 tick", got, detail)

# ---------------------------------------------------------------------------
# The SECOND LEG of pass 5, landed from PR #2. Both legs read the same corpus
# under lens L1 without seeing each other, so some checks below re-prove a defect
# the block above also proves, from different evidence. Neither is deleted: two
# independent reproductions of one defect are worth more than one.
# ---------------------------------------------------------------------------
# ---- P8.18: the resolution floor is the vendor's granularity FOR THE NAME ----
# `decimals = min(ticks)` pinned the floor to the COARSEST print in the window, where the
# comment two lines above it says "the smallest decimal step the vendor actually prints for
# this name". WSO prints reportedEPS '4' for 2026-06-30 — one row of sixteen — and that one
# row moved the floor from +/-0.1520% to +/-15.1979% and buried a measurable -5.2806% bias.
print("\nP8.18  the resolution floor is the vendor's granularity FOR THE NAME, not its coarsest print")
_wso = C.load_cached("WSO", "EARNINGS")
_wq = _wso["payload"]["quarterlyEarnings"]
_prints = [p for r in _wq[:8] for p in (r["estimatedEPS"], r["reportedEPS"])]
check("P8.18 the shipped WSO window really does carry the one-print '4' and fifteen cents",
      _prints.count("4") == 1 and sum(1 for p in _prints
                                      if "." in p and len(p.split(".")[-1]) == 2) >= 13,
      f"{_prints}")
bw = C.bias_and_resolution(_wq, AS_OF)
check("P8.18 WSO's floor is a cent, not a dollar: decimals 2 and +/-0.152%, not 0 and +/-15.198%",
      bw["decimals"] == 2 and abs(bw["resolution"] - 0.001520) < 5e-6,
      f"decimals {bw['decimals']} resolution +/-{bw['resolution']:.4%}")
check("P8.18 and WSO's -5.28% surprise bias IS assertable — the year-1 anchor takes it",
      bw["assertable"] is True and abs(bw["bias"] + 0.052806) < 5e-6,
      f"bias {bw['bias']:+.4%} vs floor +/-{bw['resolution']:.4%} · {bw['note'][:48]}")
# The mode, not max(): the same window carries an estimate printed '2.1895', and taking the
# FINEST print would assert a $0.0001 tick on a name printed to the cent 15 times in 16 —
# min()'s mistake in the other direction, and this file is where that is pinned.
check("P8.18 a single 4-decimal print does NOT drag the floor below the vendor's cent",
      bw["decimals"] == 2 and any(len(p.split(".")[-1]) == 4 for p in _prints if "." in p),
      f"decimals {bw['decimals']} from prints {sorted({p for p in _prints})}")

# ---- P8.63: the split cut is the PUBLICATION date, never the period end ------
# One quarter per split ends before the ex-date and is published after it. It is ALREADY on
# the new convention, and the period-end cut divided it by the whole factor a second time.
print("\nP8.63  the split cut is the PUBLICATION date, never the fiscal period end")
n812, t812 = C.normalize_estimate_history(hist, [("2022-07-18", 20.0)])
_by = {r["fiscalDateEnding"]: r for r in n812}
check("P8.63 GOOGL 2022-06-30 (period pre-ex-date, PUBLISHED 2022-07-26) stays 1.30, not 0.065",
      abs(float(_by["2022-06-30"]["estimatedEPS"]) - 1.30) < 1e-9,
      f"{_by['2022-06-30']['estimatedEPS']} (a 20x error in the surprise record)")
check("P8.63 and its reportedEPS 1.21 is left alone with it",
      abs(float(_by["2022-06-30"]["reportedEPS"]) - 1.21) < 1e-9,
      f"{_by['2022-06-30']['reportedEPS']}")
check("P8.63 the row published BEFORE the ex-date is still rescaled 20:1",
      abs(float(_by["2022-03-31"]["estimatedEPS"]) - 1.298) < 1e-6
      and [d for d, _ in t812] == ["2022-03-31"],
      f"{_by['2022-03-31']['estimatedEPS']} touched={t812}")
_undated = [{k: v for k, v in r.items() if k != "reportedDate"} for r in hist]
try:
    C.normalize_estimate_history(_undated, [("2022-07-18", 20.0)])
    got, detail = False, "no raise — an undated row fell back to its period end"
except SourcingRaise as e:
    got, detail = e.code == "consensus.publication_row_undated", e.code
check("P8.63 a row with no publication date RAISES rather than falling back to the period end",
      got, detail)

# ---- P8.64: drop_ytd_stubs compares like with like ---------------------------
# `partial_year = d < str(fy)` put the row's RAW date against a fy_containing() month end.
# Only one side was normalised, so on a filer whose year end is not a month end the row that
# IS the year end read as a partial one — and 197c raises only on annual.quarter_missing.
print("\nP8.64  drop_ytd_stubs compares like with like (52/53-week and January-crossing filers)")
# (a) the P5.10 filer — fy end 2026-12-26, its own quarters — fed to drop_ytd_stubs at last.
# The vendor is short Q3, so the annual 3.70 is a three-quarter sum reported as a full year.
p813a_q = [{"fiscalDateEnding": d, "reportedEPS": v} for d, v in
           [("2026-03-28", "1.10"), ("2026-06-27", "1.20"), ("2026-12-26", "1.40")]]
p813a_a = [{"fiscalDateEnding": "2026-12-26", "reportedEPS": "3.70"},
           {"fiscalDateEnding": "2025-12-27", "reportedEPS": "5.02"}]
_kept, _drop = C.drop_ytd_stubs(p813a_a, p813a_q)
_r = {d["period"]: d["reason"] for d in _drop}
check("P8.64a a 52/53-week year end with a lost quarter is annual.quarter_missing, not a stub",
      _r.get("2026-12-26") == "annual.quarter_missing", str(_drop))
check("P8.64a and the complete prior year 2025-12-27 is kept",
      [r["fiscalDateEnding"] for r in _kept] == ["2025-12-27"],
      str([r["fiscalDateEnding"] for r in _kept]))
# (b) the January-crossing filer: FY2025 ends 2026-01-03 while its quarters end in 2025, so
# the raw row and its own quarters landed in DIFFERENT fiscal years and V3 never fired at
# all — the understated 6.50 survived as a complete fiscal year.
p813b_q = [{"fiscalDateEnding": d, "reportedEPS": v} for d, v in
           [("2025-04-05", "2.00"), ("2025-10-04", "2.00"), ("2026-01-03", "2.50")]]
p813b_a = [{"fiscalDateEnding": "2026-01-03", "reportedEPS": "6.50"},
           {"fiscalDateEnding": "2024-12-28", "reportedEPS": "8.00"},
           {"fiscalDateEnding": "2023-12-30", "reportedEPS": "7.50"}]
_kept, _drop = C.drop_ytd_stubs(p813b_a, p813b_q)
_r = {d["period"]: d["reason"] for d in _drop}
check("P8.64b a January-crossing year end is seen at all, and as annual.quarter_missing",
      _r.get("2026-01-03") == "annual.quarter_missing", f"dropped {_drop}")
check("P8.64b and a quarter ending 2025-04-05 belongs to the year ending 2026-01-03",
      str(C.fy_containing("2025-04-05", 12)) == str(C.fy_containing("2026-01-03", 12))
      == "2025-12-31",
      f"{C.fy_containing('2025-04-05', 12)} vs {C.fy_containing('2026-01-03', 12)}")
# and the genuine partial year is still a stub: ROL's H1 row is 184 days short of its end.
_kept, _drop = C.drop_ytd_stubs(rol_a, rol_q)
check("P8.64 a genuinely unfinished year is still annual.ytd_stub",
      len(_drop) == 1 and _drop[0]["reason"] == "annual.ytd_stub", str(_drop))


# =============================================================================
# v66 / PASS 6, LENS L2 — failure modes and silent defaults. In every block below
# the ORIGINAL published a POSITIVE verdict about a payload it had not read: a
# check that could not run is not a check that passed.
# =============================================================================
import copy as _copy


def _verdict(fn, *a, **kw):
    """Run `fn` and report ("value"|"raise"|"error", payload) — an uncoded exception is
    one of the two states several of these blocks distinguish, so a bare ValueError or
    KeyError must not be allowed to abort the file (P9.34)."""
    try:
        return ("value", fn(*a, **kw))
    except SourcingRaise as e:
        return ("raise", e)
    except Exception as e:                       # noqa: BLE001 — the defect itself
        return ("error", e)


def _code(kind, r):
    return getattr(r, "code", None) if kind in ("raise", "error") else None


_NOTE = {"Note": ("Thank you for using Alpha Vantage! Our standard API call frequency is "
                  "25 requests per day. Please visit https://www.alphavantage.co/premium/ "
                  "if you would like to target a higher API call frequency.")}
_WSO_EST = C.load_cached("WSO", "EARNINGS_ESTIMATES")["payload"]
_WSO_EARN = C.load_cached("WSO", "EARNINGS")["payload"]
_JBHT_EST = C.load_cached("JBHT", "EARNINGS_ESTIMATES")["payload"]
_JBHT_EARN = C.load_cached("JBHT", "EARNINGS")["payload"]

# ---- P9.26: V1 may not fail open in the path year1_anchor uses -----------------
# fiscal_year_anchor: `cross = next((...), None)` then `gap = None if cross is None or not
# total else ...`, and _v1() guards on `gap is not None` — so an absent annual row, or one
# printed "None", meant V1 SILENTLY DID NOT RUN, with no field saying so. P5.2's fix was
# applied to the sibling anchor_from_quarters() and never carried here.
print("\nP9.26  V1 must not fail open on an absent or 'None'-printed annual row")
_wso_none = _copy.deepcopy(_WSO_EST)
for _r in _wso_none["estimates"]:
    if "year" in str(_r.get("horizon", "")).lower() and str(_r.get("date"))[:10] == "2026-12-31":
        _r["eps_estimate_average"] = "None"          # the vendor's own idiom for an absent value
kind, r = _verdict(C.year1_anchor, _wso_none, _WSO_EARN, AS_OF)
check("P9.26 a FY2026 annual row printed 'None' RAISES consensus.annual_row_missing "
      "instead of publishing the anchor with V1 never run",
      kind == "raise" and _code(kind, r) == "consensus.annual_row_missing",
      (_code(kind, r) or f"{kind}: {r}") if kind != "value" else
      f"published anchor {r['anchor']:.4f} with gap {r['gap']} and v1 "
      f"{r.get('v1', 'ABSENT — nothing in the record says V1 did not run')!r}")
kind, r = _verdict(C.year1_anchor, _WSO_EST, _WSO_EARN, AS_OF)
check("P9.26 the shipped WSO payload still anchors at 12.1431 — and V1 now STAMPS its "
      "verdict the way V7 does",
      kind == "value" and abs(r["anchor"] - 12.1431) < 1e-4 and abs(r["gap"] - 0.0036) < 5e-5
      and "reconciles" in (r.get("v1") or ""),
      f"{kind}: " + (f"anchor {r['anchor']:.4f} gap {r['gap']:.4f} v1="
                     f"{r.get('v1', 'ABSENT')!r}" if kind == "value" else str(r)))
# The falsy-zero half, live in BOTH functions: a year-1 sum of exactly 0.0 made `gap` None
# and skipped V1 against an annual field of 5.00 — the largest disagreement the pair can have.
_zero = dict(quarterlyEstimates=[{"horizon": h, "epsEstimateAverage": 0.0} for h in
                                 ("2026-03-31", "2026-06-30", "2026-09-30", "2026-12-31")],
             annualEstimates=[{"horizon": "2026-12-31", "epsEstimateAverage": 5.00}])
kind, r = _verdict(C.fiscal_year_anchor, _zero, "2026-12-31")
check("P9.26 a quarterly sum of exactly 0.0 against an annual 5.00 fires V1 — `not total` "
      "used to skip it",
      kind == "raise" and _code(kind, r) == "consensus.annual_vs_quarters",
      (_code(kind, r) or f"{kind}: {r}") if kind != "value" else
      f"no raise: anchor {r['anchor']} annual {r['annual_cross']} gap {r['gap']}")
kind, r = _verdict(C.anchor_from_quarters, _zero, "2026-12-31")
check("P9.26 and the same zero sum fires V1 in the sibling anchor_from_quarters too",
      kind == "raise" and _code(kind, r) == "consensus.annual_vs_quarters",
      (_code(kind, r) or f"{kind}: {r}") if kind != "value" else
      f"no raise: anchor {r['anchor']} gap {r['gap']}")

# ---- P9.27: V7 may not certify agreement on a payload it could not read ---------
# `for r in earnings.get("quarterlyEarnings") or []` turned any unusable payload into "no
# quarter has reported", so `hybrid` equalled the est-only sum BY CONSTRUCTION and gap was
# exactly 0.0. earnings=None records "not run"; a GARBAGE payload got a certification.
print("\nP9.27  V7 may not certify agreement on an earnings payload it could not read")
for _label, _bad in (("a rate-limit note", _NOTE), ("an empty dict", {}),
                     ("an empty quarterlyEarnings array", {"quarterlyEarnings": []}),
                     ("a renamed key", {"quarterly_earnings": _JBHT_EARN["quarterlyEarnings"]})):
    kind, r = _verdict(C.year1_anchor, _JBHT_EST, _bad, AS_OF)
    check(f"P9.27 {_label} RAISES consensus.earnings_payload_unreadable",
          kind == "raise" and _code(kind, r) == "consensus.earnings_payload_unreadable",
          (_code(kind, r) or f"{kind}: {r}") if kind != "value" else
          f"published anchor {r['anchor']:.4f} with v7 {r['v7']!r} and "
          f"reported_quarters {r['reported_quarters']}")
# A payload that PARSES but knows nothing about the quarters that have already reported is
# the same defect wearing a valid shape: it makes the two constructions identical.
_stale = {"quarterlyEarnings": [r for r in _JBHT_EARN["quarterlyEarnings"]
                                if str(r["fiscalDateEnding"])[:10] < "2026-01-01"]}
kind, r = _verdict(C.year1_anchor, _JBHT_EST, _stale, AS_OF)
check("P9.27 a payload missing a year-1 quarter that reported months ago RAISES "
      "consensus.earnings_record_stale rather than calling it unreported",
      kind == "raise" and _code(kind, r) == "consensus.earnings_record_stale",
      (_code(kind, r) or f"{kind}: {r}") if kind != "value" else
      f"published anchor {r['anchor']:.4f}, v7 {r['v7']!r}, reported_quarters "
      f"{r['reported_quarters']} — as of {AS_OF}")
# ...and the real payload still measures the real 2.92% split, and earnings=None still skips.
kind, r = _verdict(C.year1_anchor, _JBHT_EST, _JBHT_EARN, AS_OF)
check("P9.27 the shipped JBHT pair still certifies a MEASURED 2.9% agreement on two "
      "reported quarters",
      kind == "value" and abs(r["construction_gap"] - 0.0292) < 1e-3
      and r["reported_quarters"] == ["2026-03-31", "2026-06-30"],
      f"{kind}: " + (f"{r['construction_gap']:.2%} on {r['reported_quarters']}"
                     if kind == "value" else str(r)))
kind, r = _verdict(C.year1_anchor, _JBHT_EST, None, AS_OF)
check("P9.27 and the documented skip (earnings=None) still records V7 as NOT RUN",
      kind == "value" and "not run" in r["v7"],
      f"{kind}: {r['v7'] if kind == 'value' else r}")

# ---- P9.29: V5 may not return clean for a payload it never read -----------------
# `qrows = payload.get("quarterlyEarnings") or []`: an absent, empty, renamed or null array
# produced an EMPTY FAILURE LIST, which store() reads as "internally consistent" and writes
# to disk — so load_cached() served a vendor error page as the surprise record.
print("\nP9.29  V5 may not return clean for a payload it never read")
_ALL_NONE = {"quarterlyEarnings": [
    {"fiscalDateEnding": "2026-06-30", "reportedDate": "2026-07-29", "estimatedEPS": "None",
     "reportedEPS": "None", "surprise": "None", "surprisePercentage": "None"}]}
for _label, _bad in (("a rate-limit note", _NOTE), ("an empty dict", {}),
                     ("an HTML error page", "<html>403 Forbidden</html>"),
                     ("a key typo", {"quarterlyEarning": _JBHT_EARN["quarterlyEarnings"]}),
                     ("an all-'None' payload", _ALL_NONE)):
    kind, r = _verdict(C.check_earnings_integrity, _bad)
    check(f"P9.29 V5 REFUSES {_label} instead of returning failures: []",
          kind == "raise" and _code(kind, r) == "consensus.earnings_payload_unreadable",
          (_code(kind, r) or f"{kind}: {r}") if kind != "value" else f"returned {r!r}")
_ZZ = "__ZZ929"
# v67 / P10.13: THIS LOOP USED TO READ ("EARNINGS", ...) AND ("ESTIMATES", ...). It invented
# the second name instead of reading the one the shipped cache files carry, and that invention
# is the whole reason P9.29's guard spent a release watching a string no run ever passes —
# the block certified the endpoint it had made up. The names are read OFF DISK now, so this
# check cannot pass unless the module verifies the endpoint production actually uses.
_EPS_ON_DISK = sorted({os.path.basename(_f).split(".")[1]
                       for _f in _glob.glob(os.path.join(C.CACHE_DIR, "*.json"))
                       if not os.path.basename(_f).startswith("__ZZ")})
_WANT_BY_EP = {"EARNINGS": "consensus.earnings_payload_unreadable",
               "EARNINGS_ESTIMATES": "consensus.estimates_payload_unreadable"}
# Reading the loop's subjects off disk means an empty cache dir would run it ZERO times and
# still print "0 failed", so the subjects are counted before they are used.
check("P10.13 both endpoints are present on disk for the loop below to bind on",
      sorted(_EPS_ON_DISK) == sorted(_WANT_BY_EP), str(_EPS_ON_DISK))
for _ep in _EPS_ON_DISK:
    _want = _WANT_BY_EP[_ep]
    _p = C.cache_path(_ZZ, _ep)
    if os.path.exists(_p):
        os.remove(_p)
    kind, r = _verdict(C.store, _ZZ, _ep, _NOTE)
    _cached = C.load_cached(_ZZ, _ep)
    check(f"P9.29 store() REFUSES a rate-limit note on the {_ep} endpoint and writes "
          f"nothing to disk",
          kind == "raise" and _code(kind, r) == _want and _cached is None,
          (f"{_code(kind, r) or kind}" if kind != "value" else
           f"CACHED: load_cached returns {str(_cached['payload'])[:60]!r}"))
    if os.path.exists(_p):
        os.remove(_p)
# ...and every shipped cache still passes V5, with what V5 could actually check recorded.
# `getattr`, not C.earnings_check_coverage: the helper's ABSENCE is one of the states this
# block distinguishes (the original module has no such function), and reaching for it
# unguarded aborts the file and takes the P9.34/P9.35/P9.36 blocks below with it.
_cov_fn = getattr(C, "earnings_check_coverage", None)
for _sym in ("COST", "GOOGL", "JBHT", "ROL", "WSO"):
    _pay = C.load_cached(_sym, "EARNINGS")["payload"]
    _cov = _cov_fn(_pay) if _cov_fn else None
    check(f"P9.29 the shipped {_sym} cache still passes V5, and what V5 could actually "
          f"examine is RECORDED beside it",
          C.check_earnings_integrity(_pay) == [] and bool(_cov) and _cov["est_act_pairs"] > 0,
          str(_cov) if _cov else "no earnings_check_coverage — an empty failure list is the "
                                 "only evidence, and it cannot tell 44 rows verified from "
                                 "nothing examined")

# ---- P9.34: every load-bearing failure raises WITH a .code ----------------------
# norm["annualEstimates"] raised a bare KeyError; needs_refresh's max() raised "max() arg is
# an empty sequence"; and the undated guard tested `not r.get("reportedDate")`, so the
# string "N/A" PASSED it and exploded inside _d(), BYPASSING the surprise_row_undated raise
# written for exactly that row.
print("\nP9.34  every load-bearing failure in this module raises with a .code")
kind, r = _verdict(C.current_fiscal_year, _NOTE, AS_OF)
check("P9.34 current_fiscal_year on a rate-limit note raises a CODED refusal, not KeyError",
      kind == "raise" and _code(kind, r) == "consensus.estimates_payload_unreadable",
      f"{kind}: {type(r).__name__} code={_code(kind, r)}")
kind, r = _verdict(C.fiscal_year_anchor, {}, "2026-12-31")
check("P9.34 fiscal_year_anchor on an empty dict raises a CODED refusal, not KeyError",
      kind == "raise" and _code(kind, r) == "consensus.estimates_payload_unreadable",
      f"{kind}: {type(r).__name__} code={_code(kind, r)}")
_ZZ34 = "__ZZ934"
C.store(_ZZ34, "EARNINGS", {"quarterlyEarnings": [
    {"fiscalDateEnding": "2026-06-30", "estimatedEPS": "1.00", "reportedEPS": "1.10"}]},
    verify=False)
kind, r = _verdict(C.needs_refresh, _ZZ34, "2026-08-01")
check("P9.34 a cached record whose rows carry no reportedDate raises "
      "consensus.cache_rows_undated, not 'max() arg is an empty sequence'",
      kind == "raise" and _code(kind, r) == "consensus.cache_rows_undated",
      f"{kind}: {type(r).__name__}: {str(r)[:60]} code={_code(kind, r)}")
os.remove(C.cache_path(_ZZ34, "EARNINGS"))
_na = [dict(r, reportedDate="N/A") for r in _JBHT_EARN["quarterlyEarnings"][:8]]
kind, r = _verdict(C.bias_and_resolution, _na, AS_OF)
check("P9.34 a reportedDate of 'N/A' is UNDATED, not merely present: it raises "
      "consensus.surprise_row_undated instead of 'Invalid isoformat string'",
      kind == "raise" and _code(kind, r) == "consensus.surprise_row_undated",
      f"{kind}: {type(r).__name__}: {str(r)[:60]} code={_code(kind, r)}")

# ---- P9.35: an unknown report date is not 'current' -----------------------------
# `report_dates.get(sym)` — an implicit None on the quantity that DECIDES staleness — and
# needs_refresh mapped that None to (False, "no newer report known").
print("\nP9.35  a symbol the earnings calendar did not return is not 'current'")
kind, r = _verdict(C.needs_refresh, "WSO", None)
check("P9.35 needs_refresh with no report date REFUSES rather than answering 'current'",
      kind == "raise" and _code(kind, r) == "consensus.report_date_unknown",
      (_code(kind, r) or f"{kind}: {r}") if kind != "value" else
      f"answered {r} — stale=False on a name nobody knows the report date for")
kind, r = _verdict(C.refresh_plan, ["WSO", "ROL", "TYPO"], {"ROL": "2026-10-22"})
check("P9.35 refresh_plan over a universe the calendar only partly covered names the "
      "unknowns instead of scheduling them as current",
      kind == "raise" and _code(kind, r) == "consensus.report_date_unknown"
      and "WSO" in str(r) and "TYPO" in str(r),
      (f"{_code(kind, r)}: {str(r)[:80]}" if kind != "value" else
       f"due={r['due']} current={r['current']} — WSO classified "
       f"{'current' if 'WSO' in r['current'] else 'due'}"))
kind, r = _verdict(C.refresh_plan, ["WSO", "ROL"],
                   {"WSO": "2026-07-29", "ROL": "2026-10-22"})
check("P9.35 and a fully covered universe still plans: ROL due, WSO current",
      kind == "value" and r["due"] == ["ROL"] and r["current"] == ["WSO"],
      f"{kind}: {r if kind != 'value' else (r['due'], r['current'])}")

# ---- P9.36: an unparseable annual row may not land on the KEEP side -------------
# `if not d or v is None: kept.append(r); continue` — a row printed "None" survived V3 as a
# candidate annual EPS with NO record in `dropped`, and V3's whole purpose is ROL's
# 2026-06-30 half-year masquerading as a fiscal year.
print("\nP9.36  an unparseable annual row may not land on the KEEP side of V3")
_p936_a = [{"fiscalDateEnding": "2026-06-30", "reportedEPS": "None"},
           {"fiscalDateEnding": "2025-12-31", "reportedEPS": "1.12"},
           {"fiscalDateEnding": "2024-12-31", "reportedEPS": "1.00"}]
kind, r = _verdict(C.drop_ytd_stubs, _p936_a, rol_q)
check("P9.36 an annual row the vendor printed as 'None' RAISES "
      "consensus.annual_row_unreadable instead of being kept unclassified",
      kind == "raise" and _code(kind, r) == "consensus.annual_row_unreadable",
      (_code(kind, r) or f"{kind}: {r}") if kind != "value" else
      f"kept {[x['fiscalDateEnding'] for x in r[0]]} dropped {r[1]} — the YTD stub "
      f"survived as an annual row")
kept936, drop936 = C.drop_ytd_stubs(rol_a, rol_q)
check("P9.36 and a readable ROL array is unchanged: the 0.56 H1 stub is still dropped",
      len(drop936) == 1 and drop936[0]["period"] == "2026-06-30"
      and [r["fiscalDateEnding"] for r in kept936] == ["2025-12-31"],
      f"kept {[r['fiscalDateEnding'] for r in kept936]} dropped {[d['period'] for d in drop936]}")


# =============================================================================
# v67 / PASS 7, LENS L3 — determinism and the as-of wall. Every block below is run
# at MORE THAN ONE as-of date on purpose: this file defined a single AS_OF at line
# 11 — the caches' own fetch date — and all 101 checks used it, which is why a
# quantity the as-of date could not move went three releases unnoticed.
# =============================================================================
_ROL_EARN = C.load_cached("ROL", "EARNINGS")["payload"]

# ---- P10.8: the as-of date must reach the number that gets published ----------
# `fys` is built ONLY from annualEstimates and Alpha Vantage publishes exactly two annual
# rows, so `ahead[0]` was the payload's oldest annual horizon for EVERY as-of date back to
# -infinity. P4.3 removed the wall clock from this function and the answer did not move.
print("\nP10.8  the as-of date must reach the anchor, not only days_remaining")
_AS_OFS = (_dt.date(2021, 6, 30), _dt.date(2022, 3, 1), AS_OF)
kind, r = _verdict(C.current_fiscal_year, _WSO_EST, "2021-06-30")
check("P10.8 current_fiscal_year on a 2021 as-of REFUSES instead of returning FY2026 with "
      "2010d remaining — MIN_FY_REMAINING bounded that from below only",
      kind == "raise" and _code(kind, r) == "consensus.fy_outside_payload",
      (_code(kind, r) or f"{kind}: {r}") if kind != "value" else
      f"fy_end {r['fy_end']} days_remaining {r['days_remaining']} — the payload's oldest "
      f"annual horizon, returned for any as-of date whatsoever")
_anchors = {}
for _d8 in _AS_OFS:
    _k, _r = _verdict(C.year1_anchor, _WSO_EST, _WSO_EARN, _d8)
    _anchors[str(_d8)] = round(_r["anchor"], 4) if _k == "value" else _code(_k, _r)
check("P10.8 THE PIN: the WSO anchor was BIT-IDENTICAL at 12.1431 across 2021, 2022 and "
      "2026 while the bias measured beside it was not — it may not be, and is not",
      len({v for v in _anchors.values()}) > 1 and _anchors[str(AS_OF)] == 12.1431
      and _anchors["2021-06-30"] == "consensus.fy_outside_payload"
      and _anchors["2022-03-01"] == "consensus.fy_outside_payload",
      str(_anchors))
# The two halves of 197c answered DIFFERENT fiscal years: a bias measured over the eight
# quarters reported by 2022-03-01 (+15.472%), applied to a year closing 2026-12-31, published
# 12.1431 x 1.15472 = 14.0218 — against 12.1431 x 0.94719 = 11.5019 at 2026-08-30, off one
# and the same anchor. The bias is unchanged; what is refused is pairing it with that anchor.
_b2022 = C.bias_and_resolution(_WSO_EARN["quarterlyEarnings"], _dt.date(2022, 3, 1))
_b2026 = C.bias_and_resolution(_WSO_EARN["quarterlyEarnings"], AS_OF)
kind, r = _verdict(C.year1_anchor, _WSO_EST, _WSO_EARN, _dt.date(2022, 3, 1))
check("P10.8 the 2022 bias of +15.472% can no longer be applied to a year closing 2026-12-31 "
      "(12.1431 x 1.15472 = 14.0218 against 11.5019 at 2026-08-30, one anchor, two years)",
      abs(_b2022["bias"] - 0.15472) < 5e-5 and abs(_b2026["bias"] + 0.05281) < 5e-5
      and kind == "raise" and _code(kind, r) == "consensus.fy_outside_payload",
      f"bias(2022-03-01) {_b2022['bias']:+.5f} · bias({AS_OF}) {_b2026['bias']:+.5f} · "
      + ((_code(kind, r) or str(r)) if kind != "value" else
         f"anchor {r['anchor']:.4f} x {1 + _b2022['bias']:.5f} = "
         f"{r['anchor'] * (1 + _b2022['bias']):.4f}"))
# A fiscal year is at most 53 weeks long, so the year CONTAINING the as-of date ends at most
# MAX_FY_REMAINING days after it. The bound is the length of the thing, not a tolerance, and
# an as-of date one day inside it still anchors.
# `getattr`, not C.MAX_FY_REMAINING: the constant's ABSENCE is one of the states this block
# distinguishes (the module had no upper bound at all), and reaching for it unguarded aborts
# the file and takes every check below with it — the same reason line 731 uses getattr.
check("P10.8 MAX_FY_REMAINING is 371d — 53 weeks, the longest a fiscal year runs",
      getattr(C, "MAX_FY_REMAINING", None) == 371,
      f"{getattr(C, 'MAX_FY_REMAINING', 'ABSENT — days_remaining is bounded from below only')}")
kind, r = _verdict(C.current_fiscal_year, _WSO_EST, _dt.date(2025, 12, 28))
check("P10.8 and an as-of date INSIDE the payload's coverage still resolves year 1 (368d, "
      "one day inside the bound)",
      kind == "value" and r["fy_end"] == "2026-12-31" and r["days_remaining"] == 368,
      f"{kind}: {r if kind != 'value' else (r['fy_end'], r['days_remaining'])}")
# Second-order, and the shape P9.27 closed returning through the AS-OF door: early in a
# fiscal year NO quarter of it has reported, so actual+est is the est-only sum term for term
# and V7 certified "constructions agree to 0.00%" — a measurement of nothing, printed in the
# same words as JBHT's real 2.92%. P9.27's overdue guard is structurally silent here, because
# it fires on a quarter that ENDED more than REPORTED_BY_DAYS ago and none has ended yet.
for _d8, _lab in ((_dt.date(2026, 1, 15), "mid-January"), (_dt.date(2025, 12, 28), "day 2")):
    kind, r = _verdict(C.year1_anchor, _WSO_EST, _WSO_EARN, _d8)
    check(f"P10.8 at {_d8} ({_lab} of FY2026) V7 records NOT RUN with construction_gap None, "
          f"rather than certifying 'constructions agree to 0.00%' on zero reported quarters",
          kind == "value" and r["reported_quarters"] == []
          and r["construction_gap"] is None and r["v7"].startswith("not run"),
          f"{kind}: " + (f"v7 {r['v7'][:72]!r} gap {r['construction_gap']} "
                         f"reported {r['reported_quarters']}" if kind == "value" else str(r)))
# ...and V7 still MEASURES where there is something to measure: the same payload at the
# caches' own date has two reported quarters and a real 1.66% split.
kind, r = _verdict(C.year1_anchor, _WSO_EST, _WSO_EARN, AS_OF)
check("P10.8 and at 2026-08-30 the same pair still MEASURES a 1.66% agreement on two "
      "reported quarters — the certification is withheld, not abolished",
      kind == "value" and r["reported_quarters"] == ["2026-03-31", "2026-06-30"]
      and abs(r["construction_gap"] - 0.0166) < 5e-4 and abs(r["anchor"] - 12.1431) < 1e-4,
      f"{kind}: " + (f"anchor {r['anchor']:.4f} gap {r['construction_gap']:.2%} on "
                     f"{r['reported_quarters']}" if kind == "value" else str(r)))

# ---- P10.10: the modal fiscal-year-end month, decided by data not by hash order --
# `max(set(months), key=months.count)` broke a tie by CPython's small-int hash-table layout,
# and a tie is the NORMAL case: the vendor's annualEarnings array is short and its newest row
# is a YTD stub, so one real year against one stub IS a tie.
print("\nP10.10  fy_end_month may not break a tie by set-iteration order")
_rol_a_q2 = _ROL_EARN["annualEarnings"][:2]           # 2026-06-30 stub 0.56, 2025-12-31 1.12
check("P10.10 the shipped ROL annual array really is a 1-1 tie: months 12 and 6, one row each",
      sorted(int(str(r["fiscalDateEnding"])[5:7]) for r in _rol_a_q2) == [6, 12],
      str([(r["fiscalDateEnding"], r["reportedEPS"]) for r in _rol_a_q2]))
# The SAME December filer one quarter earlier, which is the vintage nothing ever ran: the
# newest annual row is the 2026-03-31 stub carrying ROL's Q1 EPS of 0.24.
_rol_a_q1 = [{"fiscalDateEnding": "2026-03-31", "reportedEPS": "0.24"},
             {"fiscalDateEnding": "2025-12-31", "reportedEPS": "1.12"}]
_rol_q_q1 = [r for r in rol_q if str(r["fiscalDateEnding"])[:10] != "2026-06-30"]
check("P10.10 the Q1 vintage of a DECEMBER filer returns fy_end_month 12, not the stub's 3",
      C.fy_end_month(_rol_a_q1) == 12, f"{C.fy_end_month(_rol_a_q1)}")
kept1010, drop1010 = C.drop_ytd_stubs(_rol_a_q1, _rol_q_q1)
check("P10.10 so V3 FIRES on that vintage and ROL's Q1 EPS of 0.24 no longer survives in the "
      "annual array as a complete fiscal year",
      len(drop1010) == 1 and drop1010[0]["period"] == "2026-03-31"
      and abs(drop1010[0]["value"] - 0.24) < 1e-9
      and drop1010[0]["reason"] == "annual.ytd_stub"
      and [r["fiscalDateEnding"] for r in kept1010] == ["2025-12-31"],
      f"kept {[r['fiscalDateEnding'] for r in kept1010]} dropped {drop1010}")
check("P10.10 and the Q2 vintage of the SAME payload still answers 12 and still drops 0.56",
      C.fy_end_month(_rol_a_q2) == 12
      and [d["period"] for d in C.drop_ytd_stubs(_rol_a_q2, rol_q)[1]] == ["2026-06-30"],
      f"month {C.fy_end_month(_rol_a_q2)} dropped "
      f"{[d['period'] for d in C.drop_ytd_stubs(_rol_a_q2, rol_q)[1]]}")
# Every stub month a December filer can produce, not the four that happened to leave 12
# standing: {01,02,03,08,09,10,11} used to return the STUB's month and switch V3 off.
_by_month = {m: C.fy_end_month([{"fiscalDateEnding": f"2026-{m:02d}-28"},
                                {"fiscalDateEnding": "2025-12-31"}]) for m in range(1, 12)}
check("P10.10 THE PIN: all eleven stub months of a December filer now answer 12 — seven of "
      "them used to answer the stub's own month",
      set(_by_month.values()) == {12}, str(_by_month))
# A tie the data cannot settle is REFUSED, not resolved by hash order: three CLOSED fiscal
# years ending in three different months say nothing about the filer's calendar, and setting
# the newest row aside — the only row V3 can be a stub — still leaves 12 against 3.
kind, r = _verdict(C.fy_end_month, [{"fiscalDateEnding": "2026-06-30"},
                                    {"fiscalDateEnding": "2025-12-31"},
                                    {"fiscalDateEnding": "2024-03-31"}])
check("P10.10 a tie that survives dropping the newest row RAISES consensus.fy_month_ambiguous "
      "instead of being decided by arithmetic on a month number",
      kind == "raise" and _code(kind, r) == "consensus.fy_month_ambiguous",
      (_code(kind, r) or f"{kind}: {r}") if kind != "value" else f"answered {r}")
check("P10.10 and a filer with an unambiguous mode is untouched: COST still answers August",
      C.fy_end_month(cost_a) == 8, f"{C.fy_end_month(cost_a)}")

# ---- P10.13: the verification guard binds on the endpoint name on disk ---------
# `if verify and endpoint == "ESTIMATES"` — and no caller and no cache file has ever spelled
# it that way. The guard P9.29 added never ran in production.
print("\nP10.13  store()'s verification must bind on the endpoint name production uses")
# `getattr` again: the module used to carry no endpoint table at all, and that ABSENCE is the
# state this block exists to distinguish — reaching for C.ENDPOINTS unguarded would abort the
# file instead of failing the check.
_EPS_IN_MODULE = sorted(getattr(C, "ENDPOINTS", ()))
_EP_EST = getattr(C, "EP_ESTIMATES", "EARNINGS_ESTIMATES")
check("P10.13 the endpoint names the shipped cache files carry are exactly the names the "
      "module knows — nothing in this file may invent a third",
      tuple(_EPS_ON_DISK) == tuple(_EPS_IN_MODULE) and _EP_EST == "EARNINGS_ESTIMATES",
      f"on disk {_EPS_ON_DISK} · module "
      + (str(_EPS_IN_MODULE) if _EPS_IN_MODULE else
         "ABSENT — the guard carries its own string literal"))
_ZZ13 = "__ZZ1013"
_p13 = C.cache_path(_ZZ13, _EP_EST)
check("P10.13 and the filename the cache writes is derived from that same constant",
      os.path.basename(_p13) == f"{_ZZ13}.EARNINGS_ESTIMATES.json", os.path.basename(_p13))
if os.path.exists(_p13):
    os.remove(_p13)
kind, r = _verdict(C.store, _ZZ13, _EP_EST, _NOTE)
_cached13 = C.load_cached(_ZZ13, _EP_EST)
check("P10.13 a rate-limit note stored under EARNINGS_ESTIMATES — the name every caller and "
      "every cache file uses — is REFUSED and nothing reaches disk",
      kind == "raise" and _code(kind, r) == "consensus.estimates_payload_unreadable"
      and _cached13 is None,
      (_code(kind, r) or f"{kind}: {r}") if kind != "value" else
      f"CACHED: load_cached returns {str(_cached13['payload'])[:58]!r} with verified="
      f"{_cached13.get('verified')!r} — an Alpha Vantage note as a verified estimate record")
if os.path.exists(_p13):
    os.remove(_p13)
# ...and the real payload still stores, with what could be verified recorded beside it.
kind, r = _verdict(C.store, _ZZ13, _EP_EST, _WSO_EST)
check("P10.13 the shipped WSO estimates payload still stores, and its record now carries a "
      "`verified` block instead of None",
      kind == "value" and isinstance(r.get("verified"), dict)
      and r["verified"]["endpoint"] == "EARNINGS_ESTIMATES"
      and r["verified"]["dated_with_estimate"] >= 4,
      f"{kind}: " + (str(r.get("verified", "no `verified` block — the payload was written "
                                            "unverified")) if kind == "value" else str(r)))
if os.path.exists(_p13):
    os.remove(_p13)
# The invented name cannot come back: an endpoint this cache does not know is refused rather
# than written unverified, so the guard and the filename cannot drift apart a second time.
for _bad_ep in ("ESTIMATES", "earnings_estimates_v2"):
    kind, r = _verdict(C.store, _ZZ13, _bad_ep, _NOTE)
    check(f"P10.13 the endpoint name {_bad_ep!r} is REFUSED as unknown rather than written "
          f"with no check at all",
          kind == "raise" and _code(kind, r) == "consensus.endpoint_unknown",
          (_code(kind, r) or f"{kind}: {r}") if kind != "value" else f"stored {r['endpoint']}")


# =============================================================================
# v78 / PASS 18 — THE COMPOSITION BLOCKS. Every block above tests one numbered
# verification alone. V2's own docstring names V4's surprise record as its consumer
# and V5 is the gate its output has to cross to be cached, and not one check in this
# file had ever fed a V2 result to either of them. Both defects below live only in
# the composition and were invisible to the isolated tests. Every drive that can
# write redirects CACHE_DIR into a scratch path first: this module writes its vendor
# cache INSIDE the package (P7.10) and the ten shipped fixtures are read-only here.
# =============================================================================
import shutil as _shutil, tempfile as _tempfile

_G_Q = C.load_cached("GOOGL", "EARNINGS")["payload"]["quarterlyEarnings"]
_R_Q = C.load_cached("ROL", "EARNINGS")["payload"]["quarterlyEarnings"]


def _row_tolerance_worst(rows):
    """The largest V5 disagreement in `rows`, measured against the tolerance each row's OWN
    prints earn — V5's own formula, half a tick per term, read off the row instead of off the
    finest print in the whole payload. A rescale re-quantizes each row onto the tick that row
    can support, so this is the scale on which a rescaled payload has to be judged; a value
    above 1.0 is a row that disagrees with its own arithmetic by more than its own rounding
    allows, which is what a difference field left on the pre-split convention looks like."""
    worst, where = 0.0, None
    for r in rows:
        est, act = C._f(r.get("estimatedEPS")), C._f(r.get("reportedEPS"))
        sur, pct = C._f(r.get("surprise")), C._f(r.get("surprisePercentage"))
        if est is None or act is None or sur is None:
            continue
        t = {k: 10 ** (-C._printed_decimals(r[k]))
             for k in ("estimatedEPS", "reportedEPS", "surprise", "surprisePercentage")
             if C._f(r.get(k)) is not None}
        d = abs((act - est) - sur) / (0.5 * (t["estimatedEPS"] + t["reportedEPS"]
                                             + t["surprise"]))
        if pct is not None and est:
            tol_pct = (0.5 * t["surprise"] / abs(est)
                       + abs(sur) * 0.5 * t["estimatedEPS"] / (est * est)) * 100.0 \
                      + 0.5 * t["surprisePercentage"]
            d = max(d, abs(sur / abs(est) * 100.0 - pct) / tol_pct)
        if d > worst:
            worst, where = d, r.get("fiscalDateEnding")
    return worst, where


# ---- P11.126: V4 may not read the vendor's precision off a float V2 computed ----
# `r[k] = v / factor` wrote a BINARY FLOAT into the surprise record, and V4's resolution
# floor is the count of digits after the dot. str(0.34 / 1.5) is '0.22666666666666668' —
# seventeen digits of C-library formatting read as the vendor's quotation tick.
print("\nP11.126  V4's resolution floor may not be read off a float this module computed")
kind, r = _verdict(C._printed_decimals, 0.34 / 1.5)
check("P11.126 the digit counter REFUSES a Python float the way it already refuses exponent "
      "notation: a float carries no vendor print to count",
      kind == "raise" and _code(kind, r) == "consensus.tick_unreadable",
      (_code(kind, r) or f"{kind}: {r}") if kind != "value" else
      f"counted {r} decimals of {0.34 / 1.5!r} and called it the vendor's precision")
_rol_raw = C.bias_and_resolution(_R_Q, AS_OF)
check("P11.126 the shipped ROL rows raw: bias -1.199% inside a +/-1.796% floor at 2 printed "
      "decimals, so V4 does NOT assert it and the anchor takes no correction",
      _rol_raw["decimals"] == 2 and _rol_raw["assertable"] is False
      and abs(_rol_raw["resolution"] - 0.017963) < 5e-6,
      f"decimals {_rol_raw['decimals']} bias {_rol_raw['bias']:+.4%} "
      f"floor +/-{_rol_raw['resolution']:.4%} assertable {_rol_raw['assertable']}")
_rol_n, _rol_t = C.normalize_estimate_history(_R_Q, [("2027-01-01", 1.5)])
kind, _rol_v2 = _verdict(C.bias_and_resolution, _rol_n, AS_OF)
check("P11.126 and running the SAME rows through V2 first does not flip that verdict: a "
      "three-for-two rescale is uniform, so the floor holds or widens — it read 17 decimals, "
      "a +/-0.000% floor and assertable TRUE, a bias correction V4 exists to refuse",
      kind == "value" and _rol_v2["decimals"] == 2 and _rol_v2["assertable"] is False
      and _rol_v2["resolution"] >= _rol_raw["resolution"],
      f"{kind}: " + (f"decimals {_rol_v2['decimals']} bias {_rol_v2['bias']:+.4%} floor "
                     f"+/-{_rol_v2['resolution']:.4%} assertable {_rol_v2['assertable']} "
                     f"(raw floor +/-{_rol_raw['resolution']:.4%})"
                     if kind == "value" else str(_rol_v2)))
check("P11.126 every value V2 rescales comes back as a PRINTED decimal string quantized to a "
      "tick, not as a float whose repr V4 would count",
      all(isinstance(r.get(k), str) for r in _rol_n
          for k in ("estimatedEPS", "reportedEPS")),
      f"{_rol_n[0]['estimatedEPS']!r} / {_rol_n[0]['reportedEPS']!r}")
_nan_rows = [dict(_R_Q[0], estimatedEPS="NaN")] + [dict(r) for r in _R_Q[1:]]
kind, r = _verdict(C.normalize_estimate_history, _nan_rows, [("2027-01-01", 1.5)])
check("P11.126 and a vendor value of 'NaN' — a number to float() and to nothing else — is "
      "refused with a code instead of dividing into a silent nan in the surprise record",
      kind == "raise" and _code(kind, r) == "consensus.tick_unreadable",
      (_code(kind, r) or f"{kind}: {r}") if kind != "value" else
      f"rescaled to {r[0][0]['estimatedEPS']!r}")
_g_raw = C.bias_and_resolution(_G_Q, AS_OF)
_g20, _ = C.normalize_estimate_history(_G_Q, [("2027-01-01", 20.0)])
kind, _g20_v4 = _verdict(C.bias_and_resolution, _g20, AS_OF)
check("P11.126 the real GOOGL 20-for-1 over the whole shipped record: the floor may only "
      "hold or widen across a rescale, never tighten — it went +/-0.2157% -> +/-0.0431%, a "
      "fivefold collapse bought with binary formatting",
      kind == "value" and _g20_v4["resolution"] >= _g_raw["resolution"]
      and _g20_v4["decimals"] == 3,
      f"{kind}: " + (f"raw decimals {_g_raw['decimals']} floor +/-{_g_raw['resolution']:.4%} "
                     f"-> V2 decimals {_g20_v4['decimals']} floor "
                     f"+/-{_g20_v4['resolution']:.4%}" if kind == "value" else str(_g20_v4)))
_g10, _ = C.normalize_estimate_history(_G_Q, [("2027-01-01", 10.0)])
_g10_v4 = C.bias_and_resolution(_g10, AS_OF)
check("P11.126 and on a ten-for-one — the one factor a decimal print can carry exactly — the "
      "floor is EXACTLY invariant, which is what a uniform rescale of tick and scale owes",
      abs(_g10_v4["resolution"] - _g_raw["resolution"]) < 1e-12
      and abs(_g10_v4["bias"] - _g_raw["bias"]) < 1e-12,
      f"raw +/-{_g_raw['resolution']:.6%} vs V2 +/-{_g10_v4['resolution']:.6%}")

# ---- P11.127: V2's output must survive the gate its own sibling guards ----------
# V2 divided estimatedEPS and reportedEPS and left `surprise` — actual MINUS estimate, the
# same units — on the pre-split convention beside them, so the row's own redundancy was
# broken by construction: 0 V5 failures on the raw GOOGL payload, 54 on V2's output, and
# store() then refused its own sibling's work with consensus.cache_integrity.
print("\nP11.127  V2's output must pass V5 and reach the cache it is built for")
_g10c, _g10t = C.normalize_estimate_history(_G_Q, [("2022-07-18", 10.0)])
check("P11.127 the composition is real: the shipped GOOGL record is 44 quarters and the "
      "lattice cut rescales 27 of them",
      len(_G_Q) == 44 and len(_g10t) == 27 and C.check_earnings_integrity(
          {"quarterlyEarnings": _G_Q}) == [],
      f"{len(_G_Q)} rows, {len(_g10t)} rescaled, raw V5 failures "
      f"{len(C.check_earnings_integrity({'quarterlyEarnings': _G_Q}))}")
kind, _f10 = _verdict(C.check_earnings_integrity, {"quarterlyEarnings": _g10c})
check("P11.127 V5 reports ZERO failures on V2's own output — it reported 54, one example "
      "being a printed surprise of -0.06 against an implied -0.003 at a tolerance of 5e-05",
      kind == "value" and _f10 == [],
      f"{kind}: " + (f"{len(_f10)} failures, first {_f10[0]}" if kind == "value" and _f10
                     else str(_f10 if kind == "value" else _f10)))
_row10 = [r for r in _g10c if r["fiscalDateEnding"] == "2022-03-31"][0]
_rowraw = [r for r in _G_Q if r["fiscalDateEnding"] == "2022-03-31"][0]
check("P11.127 the difference field is divided by the same factor as the two values it is a "
      "difference OF — it was the one field of the four that nothing touched",
      abs(C._f(_row10["surprise"]) - C._f(_rowraw["surprise"]) / 10.0) < 1e-9,
      f"vendor surprise {_rowraw['surprise']} -> {_row10['surprise']} "
      f"(actual {_row10['reportedEPS']} minus estimate {_row10['estimatedEPS']})")
check("P11.127 and surprisePercentage is a RATIO of two amounts that both scale, so it is "
      "left exactly as the vendor printed it — dividing it would be the mirror-image defect",
      _row10["surprisePercentage"] == _rowraw["surprisePercentage"]
      and all(r["surprisePercentage"] == q["surprisePercentage"]
              for r, q in zip(_g10c, _G_Q) if "surprisePercentage" in q),
      f"{_rowraw['surprisePercentage']} -> {_row10['surprisePercentage']}")
_g20c, _ = C.normalize_estimate_history(_G_Q, [("2022-07-18", 20.0)])
_w20, _w20where = _row_tolerance_worst(_g20c)
_wraw, _ = _row_tolerance_worst(_G_Q)
check("P11.127 and on the real 20-for-1, where a decimal print cannot carry a cent divided "
      "by twenty, every rescaled row still satisfies its own arithmetic INSIDE the tolerance "
      "its own prints earn; a difference field left unrescaled sits many times outside it",
      _w20 <= 1.0 and _wraw <= 1.0,
      f"worst row {_w20where} at {_w20:.2f} of its own tolerance (raw payload {_wraw:.2e})")
# store() is the gate that refused V2's work, so the composition is driven all the way to
# disk — into a scratch directory, because this module's cache lives inside the package.
_scratch = _tempfile.mkdtemp(prefix="consensus-cache-")
_ZZ127, _real_cache = "__ZZ11127", C.CACHE_DIR
C.CACHE_DIR = _scratch
try:
    kind, r = _verdict(C.store, _ZZ127, "EARNINGS",
                       {"symbol": "GOOGL", "quarterlyEarnings": _g10c})
    _cached127 = C.load_cached(_ZZ127, "EARNINGS")
finally:
    C.CACHE_DIR = _real_cache
check("P11.127 store() ACCEPTS V2's output and it reaches the cache with all 44 rows "
      "verified — it used to refuse with consensus.cache_integrity naming 54 rows that "
      "failed their own arithmetic, so V2's work could never be cached at all",
      kind == "value" and _cached127 is not None
      and _cached127["verified"]["redundancy_checked"] == 44,
      (f"{_code(kind, r)}: {str(r)[:90]}" if kind != "value" else
       f"verified {_cached127['verified']}"))
check("P11.127 and the drive above wrote nothing into the shipped cache directory",
      C.CACHE_DIR == _real_cache
      and not os.path.exists(os.path.join(_real_cache, f"{_ZZ127}.EARNINGS.json")),
      f"CACHE_DIR back to {os.path.basename(_real_cache)}")
_shutil.rmtree(_scratch)

# ---- P11.130: the report date that DECIDES staleness is read, not merely present -
# `if _d(str(last_report_date)) > newest` sat three lines under a guard that tested the same
# value for being None and for nothing else. Presence is not readability — P9.34's own words
# — and this is the one date field that fix did not reach.
print("\nP11.130  the report date that decides staleness is tested for READABILITY")
for _bad in ("N/A", "", "2026-13-01"):
    kind, r = _verdict(C.needs_refresh, "WSO", _bad)
    check(f"P11.130 needs_refresh('WSO', {_bad!r}) refuses WITH a code — it came out as a "
          f"bare ValueError from inside fromisoformat, and interventions.Handler buckets an "
          f"uncoded raise where it can never group with its own recurrences",
          kind == "raise" and _code(kind, r) == "consensus.report_date_unreadable",
          f"{kind}: {type(r).__name__}: {str(r)[:64]} code={_code(kind, r)}")
kind, r = _verdict(C.refresh_plan, ["WSO", "ROL"], {"WSO": "2026-07-29", "ROL": "N/A"})
check("P11.130 the plan builder does it too, on a real two-ticker universe: the unreadable "
      "dates are NAMED together and refused with a code, not died on inside the first symbol",
      kind == "raise" and _code(kind, r) == "consensus.report_date_unreadable"
      and "ROL" in str(r),
      f"{kind}: {type(r).__name__}: {str(r)[:64]} code={_code(kind, r)}")
kind, r = _verdict(C.needs_refresh, "WSO", None)
check("P11.130 an ABSENT date keeps its own code — a calendar that did not return the name "
      "and a calendar that returned it unreadable are two vendor faults, not one bucket",
      kind == "raise" and _code(kind, r) == "consensus.report_date_unknown",
      f"{kind}: {_code(kind, r)}")
kind, r = _verdict(C.refresh_plan, ["WSO", "ROL"],
                   {"WSO": "2026-07-29", "ROL": "2026-10-22"})
check("P11.130 and a universe of readable dates still plans exactly as it did: ROL due, "
      "WSO current",
      kind == "value" and r["due"] == ["ROL"] and r["current"] == ["WSO"],
      f"{kind}: {r if kind != 'value' else (r['due'], r['current'])}")


print(f"\n{'='*58}\n  {ok} passed, {fail} failed\n{'='*58}")
sys.exit(1 if fail else 0)
