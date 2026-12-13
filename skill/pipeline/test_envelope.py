"""Fixtures for pipeline/envelope.py — pinned by the MUSA acceptance pair."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import envelope as E

ok = fail = 0
def check(name, cond, detail=""):
    global ok, fail
    print(f"  {'PASS' if cond else 'FAIL'}  {name}" + (f"   {detail}" if detail else ""))
    ok, fail = ok + bool(cond), fail + (not cond)

def raises(name, fn, code):
    """Every refusal in this package is a NAMED one — the code is the assertion."""
    try:
        got = fn()
        check(name, False, f"no raise: {got!r}")
    except E.Raise as e:
        check(name, e.code == code, f"got {e.code} want {code}")

# The analysis date is an INPUT to this module as of v61 (P4.3): it is stamped on the result,
# and a date nobody supplied is not a date. Every call below therefore carries one.
ASOF = "2026-08-31"

print("\nENVELOPE  the Phase-0 certified-envelope test (rule 3b)")

# MUSA, the name that made this rule necessary: 18.494m diluted x $503.19 = $9.31bn
musa = E.envelope_test(18_494_000, 503.19, as_of=ASOF)
check("MUSA on the test day is NEAR_BOUNDARY, not a silent pass",
      musa["verdict"] == "NEAR_BOUNDARY", musa["verdict"])
check("and it is NOT ladder-eligible", musa["ladder_eligible"] is False)
check("and it is NOT certifiable", musa["certifiable"] is False)

# MUSA four sessions earlier: $567.90 -> $10.50bn. Same name, other side of the floor.
musa_before = E.envelope_test(18_494_000, 567.90, as_of=ASOF)
check("MUSA four sessions earlier is ALSO NEAR_BOUNDARY — the point of the band",
      musa_before["verdict"] == "NEAR_BOUNDARY",
      "a name that crosses the floor inside one week is not certifiable on either side")

check("a clear large cap PASSES",
      E.envelope_test(220_000_000, 115.0, as_of=ASOF)["verdict"] == "PASS")
check("a clear small cap FAILS",
      E.envelope_test(20_000_000, 40.0, as_of=ASOF)["verdict"] == "FAIL")
check("a FAIL may still run, but is not certified",
      E.envelope_test(20_000_000, 40.0, as_of=ASOF)["certifiable"] is False)
# v61 · P5.9. THIS ASSERTED THE DEFECT. `verdict="UNKNOWN"` was a three-key dict — no
# `ladder_eligible`, no `provenance` — which `format_line` then died on with KeyError, which
# `assert_no_level` waved through, and which reads exactly like a FAIL at `certifiable=False`.
# A missing input raises. It never falls back.
raises("P5.9: a missing input RAISES rather than returning a three-key UNKNOWN verdict",
       lambda: E.envelope_test(48_500_000, None, as_of=ASOF), "envelope.input_absent")
raises("P5.9: and the same on the other input",
       lambda: E.envelope_test(None, 503.19, as_of=ASOF), "envelope.input_absent")
check("P5.9: 'UNKNOWN' is gone from the verdict vocabulary — an unknown envelope and a "
      "below-floor one are no longer indistinguishable",
      "UNKNOWN" not in {E.envelope_test(s_, c_, as_of=ASOF)["verdict"] for s_, c_ in
                        ((18_494_000, 503.19), (220_000_000, 115.0), (20_000_000, 40.0))})
_truncated = dict(verdict="UNKNOWN", reason="shares or close unavailable at Phase 0",
                  certifiable=False)          # the exact dict the old code returned
raises("P5.9: and the conformance guard REFUSES that dict instead of passing it — a guard "
       "that iterates the fields it was handed cannot see the ones that are absent",
       lambda: E.assert_no_level(_truncated), "envelope.incomplete_result")
check("P5.9: format_line no longer meets a result it cannot print",
      E.format_line(E.envelope_test(48_500_000, 200.0, as_of=ASOF)).startswith("ENVELOPE"))

# v61 · P5.9, the other half: THE PHASE CLAIM. This module's docstring said "Both inputs are
# known at Phase 0 on every route" while `sources.plan(["shares_outstanding","current_close"],
# "pre_lock")` RAISED — which is *why* the None path was reachable. The claim is now recorded
# in the registry as its own narrow pin, and the wall it must not move is asserted beside it.
import sources as S
check("P5.9: `envelope_close` is PINNED and PRE-LOCK, so the envelope test's second input is "
      "obtainable at Phase 0 on every route",
      S.REGISTRY["envelope_close"][2] == "pre_lock" and
      S.plan(["shares_outstanding", "envelope_close"], phase="pre_lock")["by_provider"] != {})
check("P5.9: and `current_close` DID NOT MOVE — it is price-derived, any consumer may print "
      "it, and it stays post-lock",
      S.REGISTRY["current_close"][2] == "post_lock")
try:
    S.plan(["shares_outstanding", "current_close"], phase="pre_lock")
    check("P5.9: the wall still stands on the general close", False, "no raise")
except S.Raise as e:
    check("P5.9: the wall still stands on the general close — a pre-lock `current_close` "
          "still raises phase_violation", e.code == "sources.phase_violation", e.code)
check("P5.9: the exemption is written where rule 220 says pins are written, and names its "
      "one consumer",
      "envelope_test" in S.REGISTRY["envelope_close"][1] and
      S.audit() == [], str(S.audit()))

# v61 · P4.3. `tested_at` was `_dt.date.today()`, on a skill whose stated feature is as-of
# backtesting: a 2024 backtest stamped 2026 on its own verdict.
raises("P4.3: no as-of date is a REFUSAL, not a silent read of the wall clock",
       lambda: E.envelope_test(18_494_000, 503.19), "envelope.as_of_required")
check("P4.3: the result is stamped with the AS-OF DATE, not today",
      E.envelope_test(18_494_000, 503.19, as_of="2024-03-31")["tested_at"] == "2024-03-31",
      E.envelope_test(18_494_000, 503.19, as_of="2024-03-31")["tested_at"])
# Read CODE, not prose: the comment two lines above the fix QUOTES the deleted call, and a
# checker that cannot tell an instruction from a description of one is C13's own v60 lesson.
_code = "\n".join(l.split("#")[0] for l in
                  open(E.__file__, encoding="utf-8").read().splitlines())
check("P4.3: and nothing in the module can reach a clock any more — the datetime import went "
      "with the default it existed for",
      "date.today" not in _code and "import datetime" not in _code)

# THE WALL. This is the whole reason the test can run at Phase 0.
for case in (E.envelope_test(18_494_000, 503.19, as_of=ASOF),
             E.envelope_test(220_000_000, 115.0, as_of=ASOF)):
    try:
        E.assert_no_level(case); leaked = False
    except E.EnvelopeLeak:
        leaked = True
    check(f"result leaks no level ({case['verdict']})", not leaked)
check("no field of the result carries the market cap",
      all(str(9_306_000_000)[:5] not in str(v) for v in
          E.envelope_test(18_494_000, 503.19, as_of=ASOF).values()))
check("the printed line carries no level",
      "9" not in E.format_line(musa).split("—")[0],
      E.format_line(musa)[:70])

# v67 · P10.5. THE INPUT, NOT THE CLOCK. P4.3 stopped this module reading `date.today()` for
# `tested_at`, and the check above proves it; the CLOSE beside that stamp then arrived from
# `sources.truncate_series`, whose held-aside tail was bounded below by the cut and above by
# NOTHING. So on a backtest the number came from today and the stamp came from the caller, and
# the provenance field asserted a date the number beside it did not come from — P4.3's own
# failure shape re-entering through the input, in the module that exists because the MUSA pair
# mis-certified an envelope. The chain is asserted end to end here, because neither half is
# wrong on its own: envelope.py cannot see where its close came from, and sources.py cannot see
# what its tail is used for.
import datetime as _dt105
_D, _V = [], []
_d = _dt105.date(2016, 9, 1)
while _d <= _dt105.date(2026, 8, 31):
    _D.append(_d.isoformat())
    _d += _dt105.timedelta(days=1)
_CUT = _D.index("2024-06-15")
_V = [60.00] * (_CUT + 1) + [round(60.00 + (40.52 - 60.00) * (j + 1) / (len(_D) - _CUT - 1), 2)
                             for j in range(len(_D) - _CUT - 1)]
_SHARES = 200_000_000                       # 200m x $60.00 = $12.0bn: INSIDE the envelope
_head, _hv, _held = S.truncate_series(_D, _V, at="2024-06-15")
_close = _held[-1][1]
_verdict = E.envelope_test(_SHARES, _close, as_of="2024-06-15")
check("P10.5: the Phase-0 close is the AS-OF bar, so an in-envelope name is certified — "
      "`envelope_close` is pinned to the tail `truncate_series` holds aside, and that tail ran "
      "to the end of the FETCHED series, so the close was TODAY'S",
      _held[-1][0] == "2024-06-15" and _close == 60.00
      and _verdict["verdict"] == "PASS" and _verdict["certifiable"] is True
      and _verdict["ladder_eligible"] is True and _verdict["tested_at"] == "2024-06-15",
      f"{_held[-1]} -> {_verdict['verdict']} / {_verdict['tested_at']}")
_today = E.envelope_test(_SHARES, _V[-1], as_of="2024-06-15")
check("P10.5: and the number it used to be handed — the fetch's own last bar, $40.52 on "
      "2026-08-31 — returns FAIL, certifiable False, ladder_eligible False, STAMPED 2024-06-15: "
      "an in-envelope name de-certified and dropped out of the acceptance ladder by a close "
      "from two years after its own verdict",
      _today["verdict"] == "FAIL" and _today["certifiable"] is False
      and _today["ladder_eligible"] is False and _today["tested_at"] == "2024-06-15",
      f"{_V[-1]} -> {_today['verdict']} / {_today['tested_at']}")
check("P10.5: same shares, same as-of date, opposite verdict — the whole difference is WHICH "
      "BAR the pinned close is, and only the chain can see it",
      _verdict["verdict"] != _today["verdict"]
      and _verdict["tested_at"] == _today["tested_at"])
check("P10.5: and nothing in the certified result leaks the level it was decided on",
      E.assert_no_level(_verdict) and "60.0" not in E.format_line(_verdict))

print(f"\n{'='*58}\n  {ok} passed, {fail} failed\n{'='*58}")
sys.exit(1 if fail else 0)
