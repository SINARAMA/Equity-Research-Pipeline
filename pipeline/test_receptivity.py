"""pipeline/test_receptivity.py — v44. Every case is pinned by a live defect or a live payload."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import receptivity as R

P = F = 0
def ok(c, name, detail=""):
    global P, F
    if c: P += 1; print(f"  PASS  {name}")
    else: F += 1; print(f"  FAIL  {name}  {detail}")

def raises(fn, code, name):
    try:
        fn(); ok(False, name, "no raise")
    except R.Raise as e:
        ok(e.code == code, name, f"got {e.code} want {code}")

print("\n-- plan() and the price-blind wall")
pre = R.plan("GWW", phase="pre_lock")
post = R.plan("GWW", phase="post_lock")
ok(len(post) == 3, "post-lock plan emits all three calls", str(len(post)))
ok(len(pre) == 2, "pre-lock plan emits two — twelve_data dropped, its revision\n#   endpoints 403 below the `ultra` plan and Alpha Vantage already carries the counts",
   str(len(pre)))
ok(not any(p["key"] == "multiple_percentile" for p in pre),
   "PRE-LOCK PLAN OMITS THE PRICE-BEARING CALL — the wall")
ok(all(p["tool"] == p["tool"].upper() for p in post), "tool slugs are literal, not invented")
ok(post[0]["arguments"] == {"symbol": "GWW"}, "arguments fixed by the module, not the caller")
raises(lambda: R.plan("GWW", phase="whenever"), "receptivity.bad_phase", "bad phase raises")

print("\n-- read_multiple_percentile against the LIVE GWW 5Y payload shape")
# The real feed repeats the final bar as a bare quote with no volume. De-duplication by date
# is not cosmetic: without it the last close is double-counted and the percentile is wrong.
graph = [{"date": f"W{i:03d}", "price": 400.0 + i * 3.5, "volume": 1000} for i in range(260)]
graph.append({"date": "W259", "price": 1306.3})          # the duplicate bare quote
payload = {"data": {"results": {"graph": graph}}}
r = R.read_multiple_percentile(payload)
ok(r["n"] == 260, "duplicate final bar de-duplicated", f"n={r['n']}")
ok(r["current"] == 400.0 + 259 * 3.5, "current = last DISTINCT close")
ok(abs(r["percentile"] - 99.6) < 0.2, "monotone series puts today at the top", str(r["percentile"]))
ok("PRICE percentile" in r["basis"],
   "THE SUBSTITUTION IS NAMED — a price percentile is not a multiple percentile")
r2 = R.read_multiple_percentile(payload, current=500.0)
ok(0 < r2["percentile"] < 15, "explicit current is honoured", str(r2["percentile"]))
raises(lambda: R.read_multiple_percentile({"data": {"results": {"graph": graph[:50]}}}),
       "receptivity.thin_series", "thin series raises rather than asserting")

print("\n-- read_short_interest")
rows = [{"settlement_date": "2026-06-30", "short_interest": 1_000_000},
        {"settlement_date": "2026-07-15", "short_interest": 1_100_000},
        {"settlement_date": "2026-07-31", "short_interest": 1_320_000}]
s = R.read_short_interest({"data": {"results": rows}}, adv_shares=1_200_000)
ok(s["short_interest"] == 1_320_000, "takes the LATEST settlement, not the first row")
ok(abs(s["days_to_cover"] - 1.1) < 1e-9, "days-to-cover derived when the vendor omits it")
ok(abs(s["delta_vs_prior"] - 0.2) < 1e-9, "trend vs prior period", str(s["delta_vs_prior"]))
ok(R.read_short_interest({"data": {"results": list(reversed(rows))}},
                         adv_shares=1_200_000)["settlement"]
   == "2026-07-31", "row order in the payload cannot change the answer "
                    "(adv_shares supplied — v61/P5.12: a payload with no days-to-cover and no "
                    "ADV is a PARSER FAILURE now, not a dict with a None in it)")
raises(lambda: R.read_short_interest({"data": {"results": []}}),
       "receptivity.no_short_interest", "empty payload raises")

print("\n-- read_revisions, against the REAL cached EARNINGS_ESTIMATES payloads")
import json, glob
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state", "consensus_cache")
files = sorted(glob.glob(os.path.join(CACHE, "*EARNINGS_ESTIMATES*.json")))
ok(len(files) >= 5, "cached estimate payloads present", f"{len(files)} files")

# THE DEFECT THIS PINS: the vendor returns its two `fiscal year` rows in DESCENDING date
# order. Reading position 0 as "current" gave GOOGL +0.47 where the current year says +1.00.
exp = {"COST": ("2026-08-31", 4.0, 4.0, 0.0),
       "GOOGL": ("2026-12-31", 47.0, 0.0, 1.0),
       "JBHT": ("2026-12-31", 22.0, 0.0, 1.0)}
for f in files:
    d = json.load(open(f)); sym = d["symbol"]
    r = R.read_revisions(d, as_of="2026-08-30")
    if sym in exp:
        fy, u, dn, b = exp[sym]
        ok(r["fy_end"] == fy, f"{sym}: selects the CURRENT fiscal year by date", r["fy_end"])
        ok(r["up"] == u and r["down"] == dn, f"{sym}: counts off the selected row",
           f"{r['up']}/{r['down']}")
        ok(abs(r["breadth"] - b) < 1e-9, f"{sym}: breadth {b}", str(r["breadth"]))
    ok(-1.0 <= r["breadth"] <= 1.0, f"{sym}: breadth in [-1,1]", str(r["breadth"]))

g = R.read_revisions(json.load(open(os.path.join(CACHE, "GOOGL.EARNINGS_ESTIMATES.json"))),
                     as_of="2026-08-30")
ok(g["breadth"] == 1.0,
   "GOOGL current-year breadth is +1.00, NOT the +0.47 position-0 would have given")
ok(g["drift"] is not None and g["drift"] > 0, "30-day consensus drift computed", str(g["drift"]))
ok(R.read_revisions(json.load(open(os.path.join(CACHE, "WSO.EARNINGS_ESTIMATES.json"))),
                    as_of="2026-08-30")["breadth"] < 0,
   "WSO reads NEGATIVE — the instrument discriminates")

raises(lambda: R.read_revisions({"payload": {"estimates": [
    {"horizon": "fiscal year", "date": "2019-12-31",
     "eps_estimate_revision_up_trailing_30_days": 3}]}}, as_of="2026-08-30"),
    "receptivity.fy_rows_stale", "every row already ended -> raise, never reach back")
raises(lambda: R.read_revisions({"payload": {"estimates": [
    {"horizon": "fiscal year", "date": "2026-12-31",
     "eps_estimate_revision_up_trailing_30_days": 0,
     "eps_estimate_revision_down_trailing_30_days": 0,
     "eps_estimate_analyst_count": 2}]}}, as_of="2026-08-30"),
    "receptivity.thin_coverage", "zero revisions under thin coverage is not a zero reading")
z = R.read_revisions({"payload": {"estimates": [
    {"horizon": "fiscal year", "date": "2026-12-31",
     "eps_estimate_revision_up_trailing_30_days": 0,
     "eps_estimate_revision_down_trailing_30_days": 0,
     "eps_estimate_analyst_count": 20}]}}, as_of="2026-08-30")
ok(z["breadth"] == 0.0, "zero revisions WITH real coverage is a genuine 0.0, not missing")
raises(lambda: R.read_revisions({}), "receptivity.no_revisions", "empty payload raises")
b = g

print("\n-- v64 / P8.24: the 30-day drift had a SIGNED denominator and a truthiness guard")
# `(avg - avg30) / avg30` divides by a base that goes negative, so every loss-making name's
# drift carried the wrong sign; and `if (avg and avg30)` tested the NUMERATOR for truthiness,
# so a consensus collapsing to exactly 0.0 -- a real -100% -- was reported as no reading.
_dpay = lambda a, b: {"payload": {"estimates": [
    {"horizon": "fiscal year", "date": "2026-12-31", "eps_estimate_analyst_count": 20,
     "eps_estimate_revision_up_trailing_30_days": 5,
     "eps_estimate_revision_down_trailing_30_days": 1,
     "eps_estimate_average": a, "eps_estimate_average_30_days_ago": b}]}}
_dr = lambda a, b: R.read_revisions(_dpay(a, b), as_of="2026-06-30")
_imp = _dr(-0.50, -1.00)
ok(abs(_imp["drift"] - 0.50) < 1e-9,
   "A LOSS-MAKER IMPROVING -1.00 -> -0.50 DRIFTS +0.50 — it read -0.5, the wrong sign, on "
   "every loss-making name in the certified envelope", str(_imp["drift"]))
_wor = _dr(-1.00, -0.50)
ok(abs(_wor["drift"] + 1.00) < 1e-9,
   "and -0.50 -> -1.00 drifts -1.00, where it read +1.0", str(_wor["drift"]))
_col = _dr(0.0, 0.50)
ok(_col["drift"] is not None and abs(_col["drift"] + 1.00) < 1e-9,
   "a consensus collapsing +0.50 -> 0.00 is a genuine -100%, not a missing reading — the "
   "guard tested `avg` for truthiness and 0.0 is a number an analyst published",
   str(_col["drift"]))
_cross = _dr(0.40, -0.10)
ok(_cross["drift"] is None and "drift_basis" in _cross
   and _cross["drift_basis"].startswith("REFUSED"),
   "A LOSS CROSSING INTO PROFIT REFUSES BY NAME — it returned -5.0, and a bare abs() would "
   "return +5.0, both statements about how small the prior loss was",
   str(_cross.get("drift")) + " / " + str(_cross.get("drift_basis"))[:40])
_zero = _dr(0.40, 0.0)
ok(_zero["drift"] is None and "drift_basis" in _zero
   and _zero["drift_basis"].startswith("REFUSED"),
   "a zero 30-day-ago base refuses too — there is no base to measure a change against")
_nodata = R.read_revisions({"payload": {"estimates": [
    {"horizon": "fiscal year", "date": "2026-12-31", "eps_estimate_analyst_count": 20,
     "eps_estimate_revision_up_trailing_30_days": 5,
     "eps_estimate_revision_down_trailing_30_days": 1}]}}, as_of="2026-06-30")
ok(_nodata["drift"] is None and "drift_basis" in _nodata
   and _nodata["drift_basis"].startswith("NO DATA"),
   "AND A REFUSAL IS DISTINGUISHABLE FROM NO DATA — both are None and only `drift_basis` "
   "says which", str(_nodata.get("drift_basis"))[:50])
ok("drift_basis" in z and z["drift_basis"].startswith("NOT COMPUTED"),
   "the zero-revision branch says its None is 'not computed', not a zero drift")
ok(abs(_dr(-0.10, 0.50)["drift"] + 1.20) < 1e-9,
   "a POSITIVE base is untouched: +0.50 -> -0.10 is -120%, an ordinary percent change",
   str(_dr(-0.10, 0.50)["drift"]))
ok(g["drift"] > 0 and "drift_basis" in g and g["drift_basis"].startswith("(avg - avg30)"),
   "and the live GOOGL payload still reads positive, on a stated basis", str(g["drift"]))

print("\n-- receptivity(): the half-score is not a licence")
raises(lambda: R.receptivity(revisions=b), "receptivity.input_absent",
       "STRICT RAISES when a live source is skipped")
full = R.receptivity(revisions=b, short=s, percentile=r)
ok(full["weight"] == "full", "all three present -> full weight")
ok(full["missing"] == [], "nothing still struck")
lax = R.receptivity(revisions=b, strict=False)
ok(lax["weight"] == "half" and set(lax["missing"]) == {"short", "percentile"},
   "non-strict names exactly what is still missing")

print(f"\n  test_receptivity: {P}/{P+F}")
sys.exit(1 if F else 0)
