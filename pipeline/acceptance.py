"""
pipeline/acceptance.py — THE TWIN-PAIR COMPARISON, AND THE FLOOR FIX (v56).

THE PATHOLOGY, stated precisely. `_interp` returns `table[0][1]` for every x at or below the
table's lowest edge, so on T_HOLD a price-warranted return of -10.1% and one of -90% both score
exactly 0. Any name priced far enough above its own modelled bull pins BOTH legs, and the pair
returns 0.0 = 0.0 no matter what the two analysts actually believed. That is what killed the
GWW pair, and it is the FOURTH manufactured convergence in five pairs (cap, floor, boundary,
floor).

THE FIX IS NOT TO RE-FIT THE TABLES. I nearly did that, and it would have been wrong.

**A name trading 40% above its own modelled bull IS a zero.** The score is correct. Re-fitting
T_HOLD to give it 0.37 instead of 0.00 would corrupt a correct scale to rescue a test — the
tail wagging the dog, and precisely the "adjusting the machinery in prose" that valuation.md
§166 prohibits.

**The test was reading the wrong number.** The engine already computes the raw pre-floor
quantities and rule F7-floor already MANDATES printing them: *"where any E leg sits below its
table's lowest band edge, every mandatory sensitivity prints its raw PW figures beside the
floored subscore."* Those raw figures were sitting in the output the whole time and the
comparison never looked at them.

So: the headline decides when it is informative, and the RAW LEGS decide when it is not. A
floored headline stops being evidence of agreement and becomes a signal to look one level down
— which is exactly what the §7 override was always reaching for.

WHAT THIS DOES NOT DO. It cannot re-adjudicate GWW: that pair's per-leg raw figures were not
retained, so the FAIL stands as recorded. It changes what happens NEXT time.
"""

RAISE = "acceptance."


class Raise(Exception):
    def __init__(self, code, detail=""):
        self.code, self.detail = RAISE + code, detail
        super().__init__(f"{self.code}: {detail}")


# Pre-registered tolerances that do not depend on the name.
HEADLINE_TOL = 0.5          # |F1_A - F1_B|
RAW_LEG_TOL = 0.05          # 5pp on a price-warranted RETURN, when the headline is uninformative


def _pinned(leg):
    fp = (leg or {}).get("floor_pinned") or {}
    # v60: `and` REQUIRED BOTH LEGS FLOORED. The hold leg carries 60% of E, so a leg
    # floored on hold alone reported `informative` and the pair was then adjudicated on
    # a HEADLINE that clipping had manufactured. Reproduced: two legs whose `pw6` differ
    # by 52.8pp -- against RAW_LEG_TOL = 0.05 -- both floor on hold, both read
    # informative, and compare() returns PASS, headline basis, |dF1| = 0.00. That is the
    # FIFTH manufactured convergence, inside the instrument built to catch the first four.
    # F7-floor's own wording is "where ANY E leg sits below its table's lowest band edge".
    return bool(fp.get("hold")) or bool(fp.get("int"))


def _capped(leg):
    return bool((leg or {}).get("cap_bound") or (leg or {}).get("capped"))


def informative(leg):
    """Is this leg's HEADLINE carrying information, or is it pinned to an extreme?

    A headline at a cap or a floor is a constant, not a measurement. Two constants matching
    tells you nothing about whether the analysts agreed."""
    return not (_pinned(leg) or _capped(leg))


def compare(leg_a, leg_b, headline_tol=HEADLINE_TOL, raw_tol=RAW_LEG_TOL):
    """Adjudicate a twin pair.

    Returns a verdict dict. The rule:
      * BOTH headlines informative  -> compare headlines at `headline_tol`.
      * EITHER headline pinned      -> the headline is not evidence. Compare the RAW
                                       price-warranted returns at `raw_tol`, and label the
                                       verdict so nobody reads it as a headline agreement.
    """
    for nm, lg in (("A", leg_a), ("B", leg_b)):
        if not isinstance(lg, dict) or "f1" not in lg:
            raise Raise("malformed_leg", f"leg {nm} has no f1")
        for k in ("pw6", "pwiv_ret"):
            if k not in lg:
                raise Raise("no_raw_legs",
                            f"leg {nm} has no {k!r}. The raw pre-floor figures are what make a "
                            f"pinned headline adjudicable; without them a floored pair cannot "
                            f"be judged at all.")

    a_inf, b_inf = informative(leg_a), informative(leg_b)
    d_head = abs(float(leg_a["f1"]) - float(leg_b["f1"]))

    # v64 · P8.58. THE VERDICT WAS ADJUDICATED ON A NUMBER THE REPORT NEVER PRINTED. `agree`
    # compared the UNROUNDED binary float against the tolerance while `delta` -- the figure
    # `report()` prints -- was rounded to 4dp, so the two could disagree. `f1_engine.f1_block`
    # returns `f1=round(f1,1)`, so F1 lives on a 0.1 grid, and over all 101x101 ordered pairs
    # on that grid EIGHT come back as 0.5000000000000001 rather than 0.5: (0.6,1.1), (1.7,2.2),
    # (3.9,4.4), (7.8,8.3) and their mirrors. Each was adjudicated FAIL while its own evidence
    # line read "FAIL · headline basis · |ΔF1| = 0.50 (tol 0.5)" -- a verdict contradicting the
    # only number a reader is shown, on a pair that SKILL.md:732 says agrees ("at <=0.5").
    # The comparison is now made against the printed value.
    # THE TOLERANCES DO NOT MOVE: HEADLINE_TOL IS STILL 0.5 AND RAW_LEG_TOL IS STILL 0.05.
    # This changes neither; it makes the comparison agree with the value the report already
    # prints, which is what a pair adjudicated at the boundary was always entitled to.
    d_print = round(d_head, 4)
    if a_inf and b_inf:
        return dict(basis="HEADLINE", informative=True,
                    delta=d_print, tolerance=headline_tol,
                    agree=d_print <= headline_tol,
                    verdict=("PASS" if d_print <= headline_tol else "FAIL"),
                    note="both headlines informative; compared directly")

    d6 = abs(float(leg_a["pw6"]) - float(leg_b["pw6"]))
    div = abs(float(leg_a["pwiv_ret"]) - float(leg_b["pwiv_ret"]))
    # v64 · P8.58, second limb. The raw-leg comparison had the same split -- `delta` published
    # at 4dp, `agree` taken on the unrounded max -- and a pw6 pair of -0.93 against -0.88
    # differences to 0.050000000000000044, printed as "worst raw leg Δ = 5.0% (tol 5%)" and
    # adjudicated FAIL (raw). Both limbs now compare the published figure, so the headline and
    # the raw basis cannot drift apart from each other again.
    worst = round(max(d6, div), 4)
    why = []
    if _pinned(leg_a) or _pinned(leg_b):
        why.append("floor-pinned")
    if _capped(leg_a) or _capped(leg_b):
        why.append("cap-bound")
    return dict(basis="RAW LEGS", informative=False,
                headline_delta=d_print,
                delta=worst, pw6_delta=round(d6, 4), pwiv_delta=round(div, 4),
                tolerance=raw_tol, agree=worst <= raw_tol,
                verdict=("PASS (raw)" if worst <= raw_tol else "FAIL (raw)"),
                note=f"headline is {' and '.join(why)} and therefore NOT EVIDENCE of agreement "
                     f"— a constant is not a measurement. Adjudicated on the raw "
                     f"price-warranted returns, which rule F7-floor already mandates printing.")


def report(v):
    """One-line human form, which must never let a raw-basis PASS read like a headline PASS."""
    if v["basis"] == "HEADLINE":
        return (f"{v['verdict']} · headline basis · |ΔF1| = {v['delta']:.2f} "
                f"(tol {v['tolerance']})")
    return (f"{v['verdict']} · RAW-LEG basis (headline uninformative: ΔF1 = "
            f"{v['headline_delta']:.2f} between two pinned constants) · worst raw leg Δ = "
            f"{v['delta']:.1%} (tol {v['tolerance']:.0%}) · Δpw6 {v['pw6_delta']:.1%} · "
            f"Δpwiv {v['pwiv_delta']:.1%}")
