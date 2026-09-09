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

# v67 · P10.6, the plan's own limb. The two windowed calls it mandates are {'window': '5Y'} and
# {'limit': 24}, and BOTH WINDOWS END AT NOW; `plan()` took no as-of, so the analysis date was
# nowhere in the mandated call. Neither vendor window can be closed from here without asserting
# a query parameter nobody has verified against the live tool, so the plan CARRIES the date and
# names the bound its reader applies — and all three readers now refuse without one.
_pl106 = R.plan("GWW", phase="post_lock", as_of="2024-06-30")
ok(all(row["as_of"] == "2024-06-30" for row in _pl106),
   "P10.6  every mandated call carries the ANALYSIS DATE", str([r["as_of"] for r in _pl106]))
ok(all("TRUNCATES at 2024-06-30" in row["bound"] for row in _pl106),
   "P10.6  and names the bound its reader must apply, because the vendor window's upper bound "
   "is NOW and cannot be closed from here without inventing a parameter",
   str(_pl106[0]["bound"])[:60])
ok(all(row["as_of"] is None and "LIVE RUN" in row["bound"] for row in R.plan("GWW")),
   "P10.6  a plan with no as-of is a LIVE plan and SAYS SO in the row — the vendor window "
   "ending now is then the correct window, exactly as `sources.truncate_series(at=None)` is "
   "correct on a live run; the readers still refuse to read it undated")
raises(lambda: R.plan("GWW", as_of="2024/06/30"), "receptivity.bad_as_of",
       "P10.6  and a malformed as-of is refused at the plan, before a call is spent on it")
ok(_pl106[0]["arguments"] == {"symbol": "GWW"},
   "P10.6  the ARGUMENTS are unchanged: this fix does not invent a vendor parameter it has not "
   "verified — rule 221, the search SELECTS and the document VERIFIES",
   str(_pl106[0]["arguments"]))

print("\n-- read_multiple_percentile against the LIVE GWW 5Y payload shape")
# The real feed repeats the final bar as a bare quote with no volume. De-duplication by date
# is not cosmetic: without it the last close is double-counted and the percentile is wrong.
#
# v67 · P10.6. THIS FIXTURE'S DATE FIELD WAS f"W{i:03d}" — SYNTHETIC ORDINALS, NOT DATES — and
# the assertion below it read `r["current"] == 400.0 + 259 * 3.5`, i.e. THE LAST ELEMENT OF THE
# LIST. So the suite was structurally incapable of telling "the latest close by date" from "the
# last row the vendor sent", and then asserted the second one. It was a fixture built out of
# the defect it stood over, the family P9.64 and P9.75 record. Real dates now, a window that
# RUNS PAST the as-of date (the only shape a backtest ever has), and the reading is asserted
# against the DATE.
import datetime as _dt106
ASOF106 = "2024-06-30"
_wk = [(_dt106.date(2019, 7, 7) + _dt106.timedelta(days=7 * i)).isoformat() for i in range(365)]
# 100 -> 300.2 by the as-of bar, then all the way back down to 97.84 by 2026: the level at the
# analysis date is the TOP of its own five-year range and the level today is the BOTTOM.
_pre = [round(100.0 + 0.77 * i, 2) for i in range(261)]
_post = [round(300.2 + (97.84 - 300.2) * (j + 1) / 104.0, 2) for j in range(104)]
graph = [{"date": d, "price": p, "volume": 1000}
         for d, p in zip(_wk, _pre + _post)]
graph.append({"date": _wk[-1], "price": _post[-1]})      # the duplicate bare quote
payload = {"data": {"results": {"graph": graph}}}
ok(len(graph) == 366 and _wk[260] == ASOF106 and _pre[-1] == 300.2 and _post[-1] == 97.84,
   "P10.6  the fixture: 365 weekly bars, 261 of them at or before 2024-06-30, running 100 -> "
   "300.2 at the as-of bar and back down to 97.84 by 2026",
   f"{_wk[0]}..{_wk[-1]} / {_pre[-1]} -> {_post[-1]}")
r = R.read_multiple_percentile(payload, as_of=ASOF106)
# v66 · P9.48. `r` IS REBOUND to a read_revisions row by the loop 40 lines below, and the
# `receptivity(...)` call at the bottom of this file then passed THAT as its `percentile` leg.
# It passed, and reported full weight, because the combiner tested the three legs for
# TRUTHINESS and never for shape — a revisions dict is truthy. The percentile reading is held
# under its own name here so the combiner's fixture is the reading it claims to be; the shape
# check is what turned this from a silent pass into a visible one.
PCTL = r
ok(r["n"] == 261, "duplicate final bar de-duplicated, and the window ENDS AT THE AS-OF DATE",
   f"n={r['n']}")
ok(r["current"] == 300.2 and r["current_bar"] == ASOF106,
   "P10.6  current = the latest close BY DATE at or before the analysis date. It was `px[-1]`, "
   "the last element of the list, in the module whose sibling reader sorts by settlement_date "
   "before taking its last row and whose other sibling's docstring says THE ROW IS SELECTED BY "
   "DATE, NEVER BY POSITION", f"{r['current']} @ {r.get('current_bar')}")
ok(abs(r["percentile"] - 99.6) < 0.2, "monotone series puts today at the top", str(r["percentile"]))
ok("PRICE percentile" in r["basis"],
   "THE SUBSTITUTION IS NAMED — a price percentile is not a multiple percentile")
r2 = R.read_multiple_percentile(payload, current=120.0, as_of=ASOF106)
ok(0 < r2["percentile"] < 15, "explicit current is honoured — a level near the FLOOR of the "
   "as-of window reads near the floor (the old fixture's 500.0 was near this one's floor and "
   "is near this one's top: same assertion, re-anchored to the new series)", str(r2["percentile"]))
raises(lambda: R.read_multiple_percentile({"data": {"results": {"graph": graph[:50]}}},
                                          as_of=ASOF106),
       "receptivity.thin_series", "thin series raises rather than asserting")

print("\n-- v67 · P10.6: two of the three struck-input readers had NO as-of at all")
# Measured on this fixture: at as_of 2024-06-30 the correct reading is percentile 99.6 on n=261
# with current 300.2 — the TOP of its own five-year range. The reader returned 0.0 on n=365
# with current 97.84, a 2026 close compared against a window that also ran to 2026: the BOTTOM.
# `c` is one of three votes on rule 205's rung and `c` enters E directly.
_wide = R.read_multiple_percentile(payload, as_of="2026-12-31")
ok(_wide["n"] == 365 and _wide["current"] == 97.84 and _wide["percentile"] == 0.0,
   "P10.6  READ TO THE END OF THE FETCHED PAYLOAD the same fixture gives percentile 0.0 on "
   "n=365 with current 97.84 — that is the number a 2024 backtest was getting, and the "
   "difference from 99.6/261/300.2 is the BOUND, not the fixture",
   f"{_wide['percentile']} / n={_wide['n']} / {_wide['current']}")
ok((r["percentile"], r["n"], r["current"]) == (99.6, 261, 300.2),
   "P10.6  while the as-of read is 99.6 on n=261 with current 300.2 — hostile (>80th) against "
   "cheap (<20th), on one window, one payload and one fixture",
   f"{r['percentile']} / n={r['n']} / {r['current']}")
_rev = R.read_multiple_percentile({"data": {"results": {"graph": list(reversed(graph))}}},
                                  as_of=ASOF106)
ok((_rev["percentile"], _rev["n"], _rev["current"]) == (r["percentile"], r["n"], r["current"]),
   "P10.6  AND PAYLOAD ORDER CANNOT MOVE THE ANSWER: `px[-1]` read the last row the vendor "
   "sent, so these same observations gave 0.0 ascending and 0.5 newest-first — two wrong "
   "answers that differ from EACH OTHER, and two legs of one acceptance pair could disagree on "
   "nothing but the order the feed replied in", f"{_rev['percentile']} vs {r['percentile']}")
raises(lambda: R.read_multiple_percentile(payload), "receptivity.as_of_required",
       "P10.6  no as-of is a REFUSAL, on read_revisions' own precedent — it took (payload, "
       "current=None) and read today's level as the end of the list")
raises(lambda: R.read_multiple_percentile(payload, as_of="2024-6-1"), "receptivity.bad_as_of",
       "P10.6  and a non-ISO as-of is refused rather than string-compared: '2024-6-1' sorts "
       "AFTER '2024-06-30'")
raises(lambda: R.read_multiple_percentile(
           {"data": {"results": {"graph": [{"date": f"W{i:03d}", "price": 400.0 + i * 3.5}
                                           for i in range(260)]}}}, as_of=ASOF106),
       "receptivity.undated_series",
       "P10.6  and THE OLD FIXTURE'S OWN SHAPE — dates 'W000'..'W259' — now RAISES: a bar that "
       "cannot be placed relative to the analysis date is not a bar this reader can admit, and "
       "the suite that stood over this defect was built out of it")

print("\n-- read_short_interest")
rows = [{"settlement_date": "2026-06-30", "short_interest": 1_000_000},
        {"settlement_date": "2026-07-15", "short_interest": 1_100_000},
        {"settlement_date": "2026-07-31", "short_interest": 1_320_000}]
s = R.read_short_interest({"data": {"results": rows}}, adv_shares=1_200_000, as_of="2026-08-30")
ok(s["short_interest"] == 1_320_000, "takes the LATEST settlement, not the first row")
ok(abs(s["days_to_cover"] - 1.1) < 1e-9, "days-to-cover derived when the vendor omits it")
ok(abs(s["delta_vs_prior"] - 0.2) < 1e-9, "trend vs prior period", str(s["delta_vs_prior"]))
ok(R.read_short_interest({"data": {"results": list(reversed(rows))}},
                         adv_shares=1_200_000, as_of="2026-08-30")["settlement"]
   == "2026-07-31", "row order in the payload cannot change the answer "
                    "(adv_shares supplied — v61/P5.12: a payload with no days-to-cover and no "
                    "ADV is a PARSER FAILURE now, not a dict with a None in it)")
raises(lambda: R.read_short_interest({"data": {"results": []}}, as_of="2026-08-30"),
       "receptivity.no_short_interest", "empty payload raises")

# v67 · P10.6, the sibling that already sorted by date and had nothing to sort against.
# `{'limit': 24}` counts 24 semi-monthly periods back from NOW, so the payload a 2024 backtest
# is handed reaches into 2026 and this reader took its last row: a 2026 settlement's
# days-to-cover published beside a 2024 as-of date.
_si106 = R.read_short_interest({"data": {"results": rows}}, adv_shares=1_200_000,
                               as_of="2026-07-20")
ok(_si106["settlement"] == "2026-07-15" and _si106["short_interest"] == 1_100_000
   and _si106["n_periods"] == 2,
   "P10.6  the LATEST SETTLEMENT AT OR BEFORE the analysis date, not the latest in the "
   "payload — it read 2026-07-31 at every as-of date, and `n_periods` counts the window that "
   "stands behind the reading rather than the 24 the vendor sent",
   f"{_si106['settlement']} / {_si106['short_interest']} / n={_si106['n_periods']}")
raises(lambda: R.read_short_interest({"data": {"results": rows}}, adv_shares=1_200_000),
       "receptivity.as_of_required",
       "P10.6  no as-of is a REFUSAL here too — of the three struck-input readers exactly ONE "
       "took the analysis date, and the asymmetry between siblings is the whole defect")
raises(lambda: R.read_short_interest({"data": {"results": rows}}, adv_shares=1_200_000,
                                     as_of="2024-06-30"),
       "receptivity.si_rows_future",
       "P10.6  and a payload whose every settlement postdates the analysis date RAISES rather "
       "than reporting one of them — there is no reading at that date")
raises(lambda: R.read_short_interest(
           {"data": {"results": [{"short_interest": 900_000}] + rows}},
           adv_shares=1_200_000, as_of="2026-08-30"),
       "receptivity.no_settlement_date",
       "P10.6  an UNDATED row raises instead of being sorted silently to the front by "
       "`r.get('settlement_date') or ''` — the settlement date is published AS this reading's "
       "provenance, so it cannot be one nobody knows")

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
full = R.receptivity(revisions=b, short=s, percentile=PCTL)
ok(full["weight"] == "full", "all three present -> full weight")
ok(full["missing"] == [], "nothing still struck")
lax = R.receptivity(revisions=b, strict=False)
ok(lax["weight"] == "half" and set(lax["missing"]) == {"short", "percentile"},
   "non-strict names exactly what is still missing")

print("\n-- v64 · P8.24: the 30-day drift on a LOSS-MAKING name")
# A negative denominator inverted the reading, so the one class of name where an estimate
# revision matters most read exactly backwards — and plausibly.
_dr = lambda avg, avg30: {"payload": {"estimates": [
    {"horizon": "fiscal year", "date": "2026-12-31",
     "eps_estimate_revision_up_trailing_30_days": 3,
     "eps_estimate_revision_down_trailing_30_days": 1,
     "eps_estimate_analyst_count": 20,
     "eps_estimate_average": avg, "eps_estimate_average_30_days_ago": avg30}]}}
_read = lambda avg, avg30: R.read_revisions(_dr(avg, avg30), as_of="2026-08-30")
ok(_read(-0.40, -0.50)["drift"] == 0.2,
   "P8.24  a loss narrowing -0.50 -> -0.40 is a 20% IMPROVEMENT, +0.20 — it published -0.20",
   str(_read(-0.40, -0.50)["drift"]))
ok(_read(-0.50, -0.40)["drift"] == -0.25,
   "P8.24  a loss widening -0.40 -> -0.50 is a 25% DETERIORATION, -0.25 — it published +0.25",
   str(_read(-0.50, -0.40)["drift"]))
ok(_read(2.50, 2.00)["drift"] == 0.25,
   "P8.24  the profitable control 2.00 -> 2.50 is unchanged at +0.25",
   str(_read(2.50, 2.00)["drift"]))
# THE SECOND LEG RAISED HERE; THE MERGE KEPT THE REFUSAL AS A NAMED None (row P8.79 carries
# the losing argument and its evidence). Its four CASES are real either way and are kept, tested
# against the shape that shipped: a refusal is None with a `drift_basis` that says which refusal
# it is, so no caller can read it as a zero and none of them silently returns a number.
_sw = _read(0.10, -0.10)
ok(_sw["drift"] is None and _sw["drift_basis"].startswith("REFUSED")
   and "crossed zero" in _sw["drift_basis"],
   "P8.24  a swing to profit -0.10 -> +0.10 crosses zero off a LOSS base and is REFUSED BY "
   "NAME; it used to publish -2.00, wrong in sign and meaningless in magnitude",
   f'{_sw["drift"]!r} / {_sw["drift_basis"][:60]}')
_sd = _read(-0.10, 0.10)
ok(_sd["drift"] is not None and abs(_sd["drift"] + 2.0) < 1e-9,
   "P8.24  the swing INTO loss off a POSITIVE base is a real percent change, -2.00, and is "
   "published — this is where the two legs of pass 5 disagreed and P8.79 records it: the base "
   "0.10 is a genuine positive estimate, so the ratio means what it says",
   str(_sd["drift"]))
_zb = _read(0.30, 0.0)
ok(_zb["drift"] is None and _zb["drift_basis"].startswith("REFUSED"),
   "P8.24  a zero base is not a base — the ratio is refused by name, not guessed",
   str(_zb.get("drift_basis"))[:60])
_ab = _read(0.30, None)
ok(_ab["drift"] is None and _ab["drift_basis"].startswith("NO DATA")
   and "30_days_ago" in _ab["drift_basis"],
   "P8.24  and an ABSENT 30-days-ago average is NO DATA, named as such and distinguishable "
   "from a refusal and from a zero — the field it is missing is in the string",
   str(_ab.get("drift_basis"))[:70])
_z0 = _read(0.30, 0.30)
_z0b = _z0["drift_basis"] if "drift_basis" in _z0 else "(no drift_basis published)"
ok(_z0["drift"] == 0.0 and "avg30" in _z0b,
   "P8.24  a GENUINELY ZERO drift is a real 0.0 with its basis named — the caller can tell it "
   "from 'not computable', which is the whole point", _z0b)
_zr = R.read_revisions({"payload": {"estimates": [
    {"horizon": "fiscal year", "date": "2026-12-31",
     "eps_estimate_revision_up_trailing_30_days": 0,
     "eps_estimate_revision_down_trailing_30_days": 0,
     "eps_estimate_analyst_count": 20}]}}, as_of="2026-08-30")
_zrb = _zr["drift_basis"] if "drift_basis" in _zr else "(no drift_basis published)"
ok(_zr["drift"] is None and "NOT COMPUTED" in _zrb,
   "P8.24  the no-revisions branch says WHY its drift is None instead of just being None", _zrb)

print("\n-- v66 · P9.48: rule 200's FULL WEIGHT was awarded on TRUTHINESS ALONE")
# `{k: v for ... if v}` asked whether three objects were non-falsy and never what they were.
# `c` enters E directly, so this is the weight on a factor input, decided by a truth value.
raises(lambda: R.receptivity(revisions="sourced", short="sourced", percentile="sourced"),
       "receptivity.input_absent",
       "P9.48  three placeholder objects reported weight 'full', all three struck inputs "
       "sourced, missing [] — a non-falsy object is not a reading")
# THE REACHABLE PATH, chained with P9.45: the 217b-mandated route-(a) reader
# `sources.read_short_interest_page` used to hand back exactly this dict on a half-rendered
# page — days_to_cover None, which is the reading rule 200 actually asks for — and the
# combiner reported full weight, all three sourced, missing [].
_half48 = {"days_to_cover": None, "pct_of_float": 2.13,
           "raw": "3.0 /2.13% of Float", "provenance": "FactSet ownership-summary"}
raises(lambda: R.receptivity(revisions=b, short=_half48, percentile=PCTL),
       "receptivity.input_absent",
       "P9.48  a short-interest reading whose days_to_cover is None RAISES, naming the leg — "
       "it scored `c` at full weight off a reading nobody had")
raises(lambda: R.receptivity(revisions=b, short=_half48, percentile=PCTL, strict=False),
       "receptivity.input_absent",
       "P9.48  and under strict=False too: a MALFORMED reading is not the ABSENCE the "
       "half-score was a concession to, and counting it as missing would be the same "
       "substitution one layer down")
raises(lambda: R.receptivity(revisions=b, short={"days_to_cover": 3.0}, percentile=PCTL),
       "receptivity.input_absent",
       "P9.48  an UNPROVENANCED dict carrying the right number RAISES — nothing says which "
       "reader produced it or from which call, so it is not evidence the input was sourced")
raises(lambda: R.receptivity(revisions={"provenance": "EARNINGS_ESTIMATES"}, short=s,
                             percentile=PCTL),
       "receptivity.input_absent",
       "P9.48  and provenance without the load-bearing field raises on the revisions leg too — "
       "each leg is checked for the number IT exists to deliver")
_full48 = R.receptivity(revisions=b, short=s, percentile=PCTL)
ok(_full48["weight"] == "full" and _full48["missing"] == []
   and set(_full48["inputs"]) == {"revisions", "short", "percentile"},
   "P9.48  and the THREE READERS' OWN OUTPUTS still combine to full weight — the check refuses "
   "shapes, not sourcing", str(_full48["weight"]))
import sources as S48
_pg48 = S48.read_short_interest_page(
    "Float (%)93.77Short Interest   3.0 Days/2.13% of FloatCurrent Valuation")
ok(R.receptivity(revisions=b, short=_pg48, percentile=PCTL)["weight"] == "full",
   "P9.48  including the route-(a) reader's own dict, which is the mandated path this defect "
   "was reachable through — the shape required is the one `sources.read_short_interest_page` "
   "actually returns", str(sorted(_pg48)))
_lax48 = R.receptivity(revisions=b, strict=False)
ok(_lax48["weight"] == "half" and set(_lax48["missing"]) == {"short", "percentile"},
   "P9.48  and a genuinely ABSENT leg is still None-and-missing, not a raise — the half-score "
   "still exists for the case it was written for")

print("\n-- v78 · P11.139: read_revisions was the ONE reader here that skipped `_asof`")
# THE MEASURED REPRO, ON THE REAL GOOGL CACHE. `asof = str(as_of)` accepted whatever the caller
# handed it while every filter in this module is a STRING comparison, which is the hazard
# `_asof`'s own message names — so the unpadded month sorts after the padded end of the month and
# selects NEXT YEAR's fiscal row. Both sibling readers already refused the same malformed date
# and this one refused nothing, which is the thing no check in this suite asserted: that the
# three readers refuse the SAME date.
_g139 = json.load(open(os.path.join(CACHE, "GOOGL.EARNINGS_ESTIMATES.json")))
_good139 = R.read_revisions(_g139, as_of="2026-08-30")
ok(_good139["fy_end"] == "2026-12-31" and _good139["breadth"] == 1.0,
   "P11.139 the well-formed as-of still reads the current fiscal year at breadth +1.00 — the "
   "repair may not buy its refusal with the reading",
   f"{_good139['fy_end']} {_good139['breadth']}")
raises(lambda: R.read_revisions(_g139, as_of="2026-8-30"), "receptivity.bad_as_of",
       "P11.139 an UNPADDED as-of is refused by the module's own validator — it returned fiscal "
       "year 2027-12-31 and breadth 0.4667 against the correct 1.0, which is the identical wrong "
       "number this function's own docstring records as the defect it was written to fix")
for _sib139, _call139 in (
        ("read_multiple_percentile", lambda: R.read_multiple_percentile(payload, as_of="2026-8-30")),
        ("read_short_interest", lambda: R.read_short_interest({"data": {"results": rows}}, as_of="2026-8-30")),
        ("read_revisions", lambda: R.read_revisions(_g139, as_of="2026-8-30"))):
    raises(_call139, "receptivity.bad_as_of",
           f"P11.139 all three readers refuse the SAME malformed as-of — {_sib139}")
# THE SECOND LIMB: the payload's own date. An unpadded fiscal-row date sorts BEFORE the true year
# end, so the row is selected as the year CONTAINING an as-of seven months after it ended.
raises(lambda: R.read_revisions({"payload": {"estimates": [
    {"horizon": "fiscal year", "date": "2026-1-31",
     "eps_estimate_revision_up_trailing_30_days": 3,
     "eps_estimate_revision_down_trailing_30_days": 1,
     "eps_estimate_analyst_count": 20}]}}, as_of="2026-08-30"),
    "receptivity.no_fy_date",
    "P11.139 a fiscal-year row carrying an UNPADDED date is refused, in the shape "
    "`no_settlement_date` and `undated_series` already use — it was selected as the FY "
    "containing a date seven months after that year ended, and nothing raised")
ok(R.read_revisions({"payload": {"estimates": [
    {"horizon": "fiscal year", "date": "2026-12-31",
     "eps_estimate_revision_up_trailing_30_days": 3,
     "eps_estimate_revision_down_trailing_30_days": 1,
     "eps_estimate_analyst_count": 20}]}}, as_of="2026-08-30")["fy_end"] == "2026-12-31",
   "P11.139 and a well-formed ISO fiscal-row date is still read — the requirement is the ISO "
   "form, not a new restriction on which years are admissible")

print("\n-- v78 · P11.143: an unparsable vendor cell escaped with no code")
# MEASURED ON THE REAL GOOGL CACHE with one vendor field made unparsable at a time: a revision
# count of 'N/A', an estimate average of the string 'None' and an analyst count of '--' each gave
# a bare ValueError whose `.code` read None, so `interventions.Handler` had nothing to route on,
# where both sibling readers raise coded refusals. `_n`'s guard covered the absent and empty
# cases only.
import copy as _copy143


def _garbage143(field, value):
    """The real payload with ONE cell of the SELECTED fiscal-year row made unparsable."""
    d = _copy143.deepcopy(_g139)
    body = d.get("payload", d)
    for row in body["estimates"]:
        if str(row.get("horizon", "")).strip().lower() == "fiscal year" \
                and str(row.get("date", "")) == "2026-12-31":
            row[field] = value
    return d


def _coded143(fn, code, name):
    """Like `raises`, but it also catches the UNCODED exception this defect was made of.

    A bare ValueError out of the cast used to abort this file with a traceback rather than
    register a verdict, and a crash is not a verdict (the P8.57 rule `_has` states)."""
    try:
        fn()
        ok(False, name, "no raise at all")
    except R.Raise as e:
        ok(e.code == code, name, f"got {e.code} want {code}")
    except Exception as e:                       # the defect itself: uncoded, unroutable
        ok(False, name,
           f"{type(e).__name__} with code {getattr(e, 'code', None)!r} — an unclassified "
           f"exception cannot be routed by interventions.Handler")


for _f143, _v143 in (("eps_estimate_revision_up_trailing_30_days", "N/A"),
                     ("eps_estimate_average", "None"),
                     ("eps_estimate_analyst_count", "--")):
    _coded143(lambda f=_f143, v=_v143: R.read_revisions(_garbage143(f, v), as_of="2026-08-30"),
              "receptivity.unreadable_estimate_cell",
              f"P11.143 an unparsable {_f143} is a CODED refusal naming the key and the value")
_det143 = None
try:
    R.read_revisions(_garbage143("eps_estimate_average", "None"), as_of="2026-08-30")
except R.Raise as _e143:
    _det143 = _e143.detail
except Exception as _e143:
    _det143 = f"UNCODED {type(_e143).__name__}"
ok(_det143 is not None and "eps_estimate_average" in _det143 and "'None'" in _det143,
   "P11.143 and the refusal NAMES the key and the value, so a caller knows which vendor cell to "
   "go and read rather than being handed a bare cast failure", str(_det143)[:120])
ok(R.read_revisions(_garbage143("eps_estimate_average", ""), as_of="2026-08-30")["drift"] is None,
   "P11.143 an EMPTY cell is still an absence and still reports breadth with a named drift "
   "basis — the coded refusal is for a cell that carries something nobody can parse, which is a "
   "different state from a cell that carries nothing")

print(f"\n  test_receptivity: {P}/{P+F}")
sys.exit(1 if F else 0)
