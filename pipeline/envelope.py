"""
pipeline/envelope.py — the Phase-0 certified-envelope test (rule 3b).

WHY THIS EXISTS. The v38.2 acceptance pair was run on MUSA at a market capitalisation of
$9.31bn against a stated >=$10bn envelope. It had been $10.50bn four sessions earlier. Only
one of the two legs disclosed the breach, and neither could have caught it earlier than it
did, because MARKET CAPITALISATION IS A POST-LOCK QUANTITY ON ROUTE (c): rule 202 makes the
price feed and every vendor overview a post-lock call, so a price-blind run could not check
its own envelope before committing to it. The pair therefore could not certify or de-certify
anything for the universe the skill claims.

THE FIX IS THE SAME SHAPE AS 202c's CAP-SWING RATIO: compute it in code, return a VERDICT and
never a level. A boolean and a band label carry no price information, so the test is
wall-conformant by construction and can run at Phase 0, before the lock, on every route.

WHAT IT MUST NOT DO. It must not return, print, log or store the market capitalisation, the
price, or any monotone function of either from which a level could be recovered. The caller
gets PASS, FAIL or NEAR_BOUNDARY and the shares/close provenance — nothing else. A test that
leaked the number would defeat the wall it was written to respect.
"""
# v61 · P4.3. `import datetime` IS GONE ON PURPOSE. Its only use was `_dt.date.today()` in the
# result stamp, on a skill whose stated feature is as-of backtesting: a 2024 backtest stamped
# its envelope verdict with 2026. There is no wall clock left in this module to reach for.

FLOOR_USD = 10_000_000_000          # the certified envelope's stated floor
NEAR_BAND = 0.10                    # +/-10% of the floor is "too close to certify on"

RAISE = "envelope."


class Raise(Exception):
    """A named refusal, in the same shape as `sources.Raise` and `receptivity.Raise`.

    v61 · P5.9. This module could raise exactly one thing -- `EnvelopeLeak` -- and it carried
    no `.code`, so the one refusal it actually needed (a missing input) had nowhere classified
    to go and returned `verdict="UNKNOWN"` instead. `interventions.Handler` routes on `.code`;
    an unclassified exception cannot be logged, counted, replayed or promoted, which is why
    every refusal in this package is a named one."""
    def __init__(self, code, detail=""):
        self.code, self.detail = RAISE + code, detail
        super().__init__(f"{self.code}: {detail}")


class EnvelopeLeak(Raise):
    """Raised where a caller asks this module for a level. It does not have one to give."""
    def __init__(self, detail=""):
        super().__init__("level_leak", detail)


# Every field a complete envelope result carries. `format_line` reads `provenance`, the
# conformance gate reads the rest, and the UNKNOWN dict carried three of the eight.
RESULT_FIELDS = ("verdict", "reason", "certifiable", "ladder_eligible",
                 "floor_usd", "near_band", "provenance", "tested_at")


def envelope_test(shares_outstanding, close, as_of=None, floor=FLOOR_USD, near_band=NEAR_BAND):
    """PASS / FAIL / NEAR_BOUNDARY, and nothing that reveals the level.

    shares_outstanding: dei:EntityCommonStockSharesOutstanding, as filed.
    close:              the certified public feed's close, pinned as `envelope_close` in
                        `sources.REGISTRY` -- PRE-LOCK, and read there as the trailing bar
                        `sources.truncate_series` holds aside, NOT as `current_close`, which
                        stays post-lock because any consumer may print it.
    as_of:              the analysis date. REQUIRED, and stamped on the result.

    Both inputs are known at Phase 0 on every route, and since v61 the REGISTRY SAYS SO: the
    claim used to be made only here while `sources.plan(["shares_outstanding",
    "current_close"], "pre_lock")` raised on the second input — which is what made the
    missing-input path reachable in the first place. The product of the two is computed,
    compared, and DISCARDED inside this function; it is never returned or stored.
    """
    # v61 · P4.3. `tested_at` was `_dt.date.today()`. On a 2024 backtest that stamped a 2026
    # date on a 2024 verdict -- a provenance field asserting the wrong thing about the run that
    # produced it. There is no default: a date the caller did not supply is not a date.
    if as_of is None:
        raise Raise("as_of_required",
                    "envelope_test needs the analysis date. Defaulting to the wall clock is "
                    "how a backtest stamps today on a verdict about 2024.")
    # v61 · P5.9. THIS RETURNED `verdict="UNKNOWN"` WITH THREE KEYS. Three things followed, and
    # all three are the same mistake: a missing input was allowed to look like an answer.
    #   * `format_line(result)` -- this module's OWN formatter -- died on `KeyError:
    #     'provenance'`, so the failure surfaced as a crash somewhere else, at some later
    #     phase, with no code on it;
    #   * `assert_no_level(result)` PASSED it, because a guard that iterates the fields it was
    #     given cannot see the fields that are absent; and
    #   * `certifiable=False` reads exactly like a FAIL, so an unknown envelope and a
    #     below-floor envelope were indistinguishable to every caller.
    # A missing input raises. It never falls back.
    if shares_outstanding is None or close is None:
        raise Raise("input_absent",
                    f"shares_outstanding={shares_outstanding!r} close={close!r} — the Phase-0 "
                    f"envelope test has no verdict without both. `shares_outstanding` is "
                    f"pinned to EDGAR and `envelope_close` to the public feed; if one did not "
                    f"answer, that is `sources.failed()`, not an UNKNOWN verdict.")
    cap = float(shares_outstanding) * float(close)          # local only; never escapes
    lo, hi = floor * (1 - near_band), floor * (1 + near_band)
    if lo <= cap <= hi:
        verdict = "NEAR_BOUNDARY"
        reason = (f"within +/-{near_band:.0%} of the ${floor/1e9:.0f}bn floor — too close to "
                  f"certify on, and OUT OF THE ACCEPTANCE LADDER whichever side it lands")
    elif cap >= floor:
        verdict, reason = "PASS", f"at or above the ${floor/1e9:.0f}bn floor"
    else:
        verdict, reason = "FAIL", (f"below the ${floor/1e9:.0f}bn floor — OUTSIDE the certified "
                                   f"envelope; the run may proceed but its output is not "
                                   f"certified and must not be ranked against in-envelope names")
    del cap
    return dict(verdict=verdict, reason=reason,
                certifiable=(verdict == "PASS"),
                ladder_eligible=(verdict == "PASS"),
                floor_usd=floor, near_band=near_band,
                provenance="dei:EntityCommonStockSharesOutstanding x certified feed close "
                           "(`sources.REGISTRY['envelope_close']`)",
                tested_at=str(as_of))


def format_line(result):
    """The one line a Phase-0 paper prints. Carries no level, by construction."""
    return (f"ENVELOPE {result['verdict']} — {result['reason']} "
            f"[{result['provenance']}]")


def assert_no_level(result):
    """Guard for the conformance gate: nothing numeric in the result may be a level.

    v61 · P5.9. IT ONLY EVER LOOKED AT THE FIELDS IT WAS HANDED, so the three-key UNKNOWN dict
    passed it cleanly -- the guard could not see the five fields that were missing, and the
    result it approved then killed `format_line` on `KeyError: 'provenance'`. Same vacuity
    family as every other check in this package that examined nothing and reported PASS: the
    shape is checked FIRST, and then the values."""
    missing = [k for k in RESULT_FIELDS if k not in result]
    if missing:
        raise Raise("incomplete_result",
                    f"envelope result is missing {missing} — it is not a verdict this gate can "
                    f"certify, and `format_line` would die on it. A truncated result must not "
                    f"pass the guard that exists to inspect results.")
    for k, v in result.items():
        if k in ("floor_usd", "near_band"):
            continue
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            raise EnvelopeLeak(f"envelope result leaked a numeric field {k!r}={v!r}")
    return True
